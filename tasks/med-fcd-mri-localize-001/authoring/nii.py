import gzip, struct, numpy as np
DT={2:np.uint8,4:np.int16,8:np.int32,16:np.float32,64:np.float64,256:np.int8,512:np.uint16,768:np.uint32}
def load(path):
    b=gzip.open(path,'rb').read() if path.endswith('.gz') else open(path,'rb').read()
    e='<' if struct.unpack('<i',b[:4])[0]==348 else '>'
    dim=struct.unpack(e+'8h',b[40:56]); dt=struct.unpack(e+'h',b[70:72])[0]
    pix=struct.unpack(e+'8f',b[76:108]); off=int(struct.unpack(e+'f',b[108:112])[0])
    slope,inter=struct.unpack(e+'2f',b[112:120])
    sform_code=struct.unpack(e+'h',b[254:256])[0]
    srow=np.array(struct.unpack(e+'12f',b[280:328])).reshape(3,4)
    n=dim[0]; shape=dim[1:1+n]
    a=np.frombuffer(b,dtype=np.dtype(DT[dt]).newbyteorder(e),count=int(np.prod(shape)),offset=off).reshape(shape,order='F')
    if slope not in (0,1) or inter!=0: a=a*slope+inter
    return np.asarray(a), dict(pixdim=pix[1:1+n],srow=srow,sform=sform_code,dt=dt)
