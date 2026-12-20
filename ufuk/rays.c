/* Same affine triangles as Volume.floor, compiled without reassociation or FMA. */
#ifdef _WIN32
int _fltused=0;
#define API __declspec(dllexport)
#else
#define API
#endif

static double wrap(double v, int span) {
    if (v < 0.) v += span;
    if (v >= span) v -= span;
    return v;
}

static double bed(const int *depth, int w, int h, double x, double y) {
    int i=(int)x, j=(int)y;
    int right=(i+1)%w;
    const int *row=depth+j*w, *next=depth+((j+1)%h)*w;
    double u=x-i, v=y-j;
    int b=row[right], c=next[i];
    if (u+v<=1.) return (row[i]*(1.-u-v)+b*u+c*v)*.01;
    return (next[right]*(u+v-1.)+b*(1.-v)+c*(1.-u))*.01;
}

API int clear_ray(const int *depth, int w, int h, double x, double y, double z,
                  double dx, double dy, double dz, double margin) {
    if (!(x >= -w*.25 && x < 1.25*w && y >= -h*.25 && y < 1.25*h &&
          dx >= -w*.6 && dx <= w*.6 && dy >= -h*.6 && dy <= h*.6)) return -1;
    for (int k=0;k<3;k++) {
        double u=k==0?x:k==1?y:x+y, v=k==0?dx:k==1?dy:dx+dy;
        if (v==0.) continue;
        double first=v<0.?u+v:u, last=v<0.?u:u+v;
        int lo=(int)first+1-((int)first>first), hi=(int)last+((int)last<last);
        for (int i=lo;i<hi;i++) {
            double f=(i-u)/v;
            double depth_here=bed(depth,w,h,wrap(x+dx*f,w),wrap(y+dy*f,h));
            if (depth_here < z+f*dz+margin) return 0;
        }
    }
    return 1;
}
