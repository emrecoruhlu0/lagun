"""Time only WebGL draw passes, via GPU queries. All cases use the same NVIDIA adapter."""
import json
import subprocess
from pathlib import Path
from statistics import median
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
GPU=r"""async ()=>{
  const ocean3=ocean,draw=ocean3.renderer
  const gl=draw.getContext(),ext=gl.getExtension('EXT_disjoint_timer_query_webgl2')
  const device=gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)
  if(!ext||!device.includes('4060'))throw Error(device+' timer unavailable')
  const next=()=>new Promise(r=>requestAnimationFrame(r))
  const render=i=>{
    ocean3.az=.31+.095*Math.sin(i*.12)
    ocean3.paint()
  }
  const passes=20
  for(let i=0;i<36;i++){for(let j=0;j<passes;j++)render(i+j);await next()}
  const list=[]
  for(let i=0;i<36;i++){
    const q=gl.createQuery()
    gl.beginQuery(ext.TIME_ELAPSED_EXT,q)
    for(let j=0;j<passes;j++)render(i+j)
    gl.endQuery(ext.TIME_ELAPSED_EXT)
    list.push(q)
    await next()
  }
  for(let i=0;i<150&&!gl.getQueryParameter(list.at(-1),gl.QUERY_RESULT_AVAILABLE);i++)await next()
  if(gl.getParameter(ext.GPU_DISJOINT_EXT))throw Error('disjoint')
  const times=list.map(q=>{
    if(!gl.getQueryParameter(q,gl.QUERY_RESULT_AVAILABLE))throw Error('pending')
    const ms=gl.getQueryParameter(q,gl.QUERY_RESULT)/1e6/passes
    gl.deleteQuery(q)
    return ms
  })
  const {calls,triangles}=draw.info.render
  return {passes,device,width:gl.drawingBufferWidth,height:gl.drawingBufferHeight,calls,triangles,
          step:current().m.t,pop:current().m.pop,plants:current().m.plants,times}
}"""


def measure():
    data={}
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11',
            '--force_high_performance_gpu','--disable-background-timer-throttling'])
        for variant,filename in [('old','Dallar-3D.html'),('wide','Ufuk-3D.html')]:
            p=b.new_page(viewport=dict(width=1440,height=900),device_scale_factor=1)
            p.goto((ROOT.parent/'raporlar'/filename).as_uri())
            p.click('button[data-arm=A]')
            p.wait_for_function("arm==='A' && !busy")
            cases=[('small',54000,'normal')] if variant=='old' else [
                   ('large',54000,'normal'),('large-full',57000,'normal'),
                   ('large-lite',57000,'lite'),('large-high',57000,'high')]
            for name,t,quality in cases:
                if variant!='old' and p.locator('#quality').input_value()!=quality:
                    p.select_option('#quality',quality)
                p.evaluate('t=>{show(nearest(data.frames,t));ocean.home()}',t)
                assert p.evaluate('current().m.t')==t
                row=p.evaluate(GPU)
                row['clock']=subprocess.check_output(['nvidia-smi','--query-gpu=clocks.gr,pstate',
                          '--format=csv,noheader'],text=True).strip()
                row['median_ms']=round(median(row['times']),4)
                row['p90_ms']=round(sorted(row['times'])[32],4)
                print(name,row['width'],row['height'],row['plants'],row['triangles'],row['median_ms'],flush=True)
                data[name]=row
            p.close()
        b.close()
    (ROOT/'graphics.json').write_text(json.dumps(data,indent=2))


if __name__=='__main__':
    measure()
