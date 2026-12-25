// CircuitCells.run() and feedback() of circuits.py, regions mode only.
//
// circuits.py is the reference. Every floating point operation keeps its order,
// so recorded worlds replay bit for bit. tanh is called back in NumPy, because
// other libraries round some values differently. native.py compiles and calls this.
use std::ptr::copy_nonoverlapping as copy;
use std::slice::{from_raw_parts as get, from_raw_parts_mut as edit};

const MOTOR_RETENTION: f64 = 0.8;

/// Field order must match FIELDS in native.py.
#[repr(C)]
pub struct Cell {
    size: usize,
    inputs: usize,
    end: usize,
    edges: usize,
    hidden: usize,
    rounds: usize,
    quiet: usize,
    noise: f64,
    // Read only.
    src: *const i64,
    dst: *const i64,
    ids: *const i64,
    sender: *const i64, // hidden index of the source, or -1
    delay: *const i64,
    weights: *const f64,
    rate: *const f64,
    lo: *const f64,
    hi: *const f64,
    recurrent: *const u8,
    genes: *const f64, // six per hidden cell
    gain: *const f64,
    leak: *const f64,
    // Updated in place.
    delta: *mut f64,
    eligible: *mut f64,
    slow: *mut f64,
    streak: *mut i8,
    cut: *mut u8,
    silent: *mut u8,
    pre_trace: *mut f64,
    post_trace: *mut f64,
    voltage: *mut f64,
    adapt: *mut f64,
    fired: *mut u8,
    history: *mut u8, // two rows
    tone: *mut f64,
    // Results of one decision.
    counts: *mut f64,
    used: *mut u8, // 1: carried a signal, 2: may be pruned now
    out: *mut f64,
    motor: *mut f64, // shared with the tanh callback
}

fn clip(x: f64, lo: f64, hi: f64) -> f64 {
    x.max(lo).min(hi)
}

/// One decision. Returns how many edges Python should examine for pruning.
#[no_mangle]
pub unsafe extern "C" fn run(c: &Cell, x: *const f64, tanh: extern "C" fn()) -> i32 {
    let (edges, hidden, outputs) = (c.edges, c.hidden, c.end - c.inputs);
    let (src, dst) = (get(c.src, edges), get(c.dst, edges));
    let (ids, sender, delay) = (get(c.ids, hidden), get(c.sender, edges), get(c.delay, hidden));
    let (weights, delta) = (get(c.weights, edges), get(c.delta, edges));
    let (recurrent, cut) = (get(c.recurrent, edges), get(c.cut, edges));
    let (genes, gain, leak) = (get(c.genes, hidden * 6), get(c.gain, hidden), get(c.leak, hidden));
    let (eligible, silent) = (edit(c.eligible, edges), edit(c.silent, edges));
    let (before, after) = (edit(c.pre_trace, edges), edit(c.post_trace, edges));
    let (voltage, adapt) = (edit(c.voltage, hidden), edit(c.adapt, hidden));
    let (fired, history) = (edit(c.fired, hidden), edit(c.history, 2 * hidden));
    let (counts, used) = (edit(c.counts, hidden), edit(c.used, edges));

    let mut values = vec![0f64; c.size];
    values[..c.inputs].copy_from_slice(get(x, c.inputs));
    for i in 0..hidden {
        values[ids[i] as usize] = fired[i] as f64;
    }
    counts.fill(0.);
    used.fill(0);
    let effective: Vec<f64> =
        (0..edges).map(|e| if cut[e] != 0 { 0. } else { weights[e] + delta[e] }).collect();
    let mut arriving = vec![0u8; hidden];
    let mut pre = vec![0f64; edges];
    let mut timing = vec![0f64; edges];
    let mut pairs = vec![0f64; edges];
    let mut drive = vec![0f64; c.size];
    let mut readout = vec![0f64; outputs];
    let mut mass = 0f64;
    let excitability = 1. + 0.25 * *c.tone.add(1);

    for _ in 0..c.rounds {
        // transmit(): axons deliver spikes after one, two or three rounds.
        for i in 0..hidden {
            arriving[i] = match delay[i] {
                1 => fired[i],
                2 => history[i],
                _ => history[hidden + i],
            };
        }
        history.copy_within(0..hidden, hidden);
        history[..hidden].copy_from_slice(fired);
        drive.fill(0.);
        for e in 0..edges {
            let mut p = if sender[e] >= 0 {
                arriving[sender[e] as usize] as f64
            } else {
                values[src[e] as usize]
            };
            if cut[e] != 0 {
                p = 0.;
            }
            if p != 0. {
                used[e] = 1;
            }
            pre[e] = p;
            if recurrent[e] != 0 {
                // timing(): both spikes sampled before integration.
                let post = values[dst[e] as usize];
                timing[e] = before[e] * post - 1.05 * after[e] * p;
                before[e] = 0.72 * before[e] + p;
                after[e] = 0.72 * after[e] + post;
            }
            drive[dst[e] as usize] += p * effective[e];
        }
        // integrate()
        for i in 0..hidden {
            let g = &genes[i * 6..i * 6 + 6];
            let current = drive[ids[i] as usize] * excitability * gain[i];
            let mut v = (g[0] * (voltage[i] * leak[i]) + g[2] * current).max(-2.);
            if fired[i] != 0 {
                v = 0.;
            }
            let spike = v >= g[1] + 0.20 * adapt[i];
            if spike {
                v = 0.;
            }
            let s = spike as u8 as f64;
            voltage[i] = v;
            fired[i] = spike as u8;
            adapt[i] = g[3] * adapt[i] + (1. - g[3]) * s;
            values[ids[i] as usize] = s;
            counts[i] += s;
        }
        // Raw pointers: Python changes this buffer during the call.
        copy(drive.as_ptr().add(c.inputs), c.motor, outputs);
        tanh();
        copy(c.motor as *const f64, values.as_mut_ptr().add(c.inputs), outputs);
        mass = MOTOR_RETENTION * mass + 1.;
        for i in 0..outputs {
            readout[i] = MOTOR_RETENTION * readout[i] + values[c.inputs + i];
        }
        for e in 0..edges {
            let to = dst[e] as usize;
            pairs[e] += if recurrent[e] != 0 {
                let sign = if weights[e] > 0. { 1. } else if weights[e] < 0. { -1. } else { 0. };
                timing[e] * sign
            } else {
                // The turn output is the first motor. Only the laboratory adds noise.
                let post = if to == c.inputs { values[to] + c.noise } else { values[to] };
                clip(pre[e], -1., 1.) * post
            };
        }
    }

    let rounds = c.rounds as f64;
    let mut ready = 0;
    for e in 0..edges {
        let pair = if cut[e] != 0 { 0. } else { pairs[e] };
        eligible[e] = 0.85 * eligible[e] + 0.15 * clip(pair / rounds, -1., 1.);
        // prune(): count silence here, Python checks the routes.
        if used[e] != 0 {
            silent[e] = 0;
        } else if recurrent[e] != 0 && cut[e] == 0 && (silent[e] as usize) < c.quiet {
            silent[e] += 1;
            if silent[e] as usize == c.quiet && (weights[e] + delta[e]).abs() < 0.25 {
                used[e] = 2;
                ready += 1;
            }
        }
    }
    for i in 0..outputs {
        *c.out.add(i) = readout[i] / mass;
    }
    ready
}

/// feedback() and consolidate().
#[no_mangle]
pub unsafe extern "C" fn feedback(c: &Cell, reward: f64) {
    let edges = c.edges;
    let tone = edit(c.tone, 2);
    tone[0] = 0.70 * tone[0] + 0.30 * reward;
    tone[1] = 0.92 * tone[1] + 0.08 * (-reward).max(0.);
    let gain = 0.5 * reward + 0.5 * tone[0];
    let (rate, lo, hi) = (get(c.rate, edges), get(c.lo, edges), get(c.hi, edges));
    let (eligible, cut) = (get(c.eligible, edges), get(c.cut, edges));
    let (delta, slow, streak) = (edit(c.delta, edges), edit(c.slow, edges), edit(c.streak, edges));
    for e in 0..edges {
        let change = gain * rate[e] * eligible[e];
        let direction = if change > 0. { 1i8 } else if change < 0. { -1 } else { 0 };
        streak[e] = if change.abs() < 1e-6 {
            0
        } else if direction * streak[e] > 0 {
            (streak[e] + direction).clamp(-8, 8)
        } else {
            direction
        };
        let kept = 0.999 * (delta[e] - slow[e]) + 0.99998 * slow[e];
        delta[e] = clip(kept + change, lo[e], hi[e]);
        slow[e] *= 0.99998;
        if streak[e].abs() == 8 && direction as f64 * delta[e] > 0. {
            slow[e] += 0.025 * (delta[e] - slow[e]);
        }
        if cut[e] != 0 {
            slow[e] = 0.;
            delta[e] = 0.;
        }
    }
}
