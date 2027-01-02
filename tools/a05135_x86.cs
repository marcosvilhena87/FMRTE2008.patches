public static partial class Auditoria052 {
    static bool Accept5135(bool success,int count) {
        return success && count==2;
    }
    // Os únicos endereços usados pertencem ao vetor privado fixado abaixo.
    public static void Run05135(byte[] image) {
        Check(IntPtr.Size==4 && Hash5134(image)=="e7ba25394eb1f69fc73814a4cbe198a45a5681670f7472a07d9ba9f2a0b3fb07");
        Module previous=mod;
        byte[] bytes={17,72,0,19};
        var pin=System.Runtime.InteropServices.GCHandle.Alloc(bytes,System.Runtime.InteropServices.GCHandleType.Pinned);
        try {
            mod=Assembly.Load(image).ManifestModule;
            IntPtr address=IntPtr.Add(pin.AddrOfPinnedObject(),1);
            Check(M512(1417).ReturnType==typeof(bool) && M512(1418).ReturnType==typeof(int));
            foreach(bool ok in new[]{false,true})
                foreach(int n in new[]{-1,0,1,2,3})
                    Check(Accept5135(ok,n)==(ok && n==2));
            using(var self=System.Diagnostics.Process.GetCurrentProcess()) {
                foreach(bool valid in new[]{false,true}) {
                    IntPtr handle=valid?self.Handle:IntPtr.Zero;
                    object reader=Blank(M512(1411).DeclaringType);
                    F(1495).SetValue(reader,handle);
                    object[] w={handle,address,new byte[]{85,0},(uint)2,IntPtr.Zero};
                    int result=(int)M512(1418).Invoke(null,w);
                    int written=((IntPtr)w[4]).ToInt32();
                    Check((result!=0)==valid && written==(valid?2:0));
                    Check(Accept5135(result!=0,written)==valid);
                    object[] r={handle,address,new byte[2],2,0};
                    bool ok=(bool)M512(1417).Invoke(null,r);
                    Check(ok==valid && (int)r[4]==(valid?2:0));
                    Check(Accept5135(ok,(int)r[4])==valid);
                    Check(BitConverter.ToInt16((byte[])r[2],0)==(valid?85:0));
                    object[] get={address,(uint)2,0};
                    byte[] value=(byte[])M512(1411).Invoke(reader,get);
                    Check((int)get[2]==(int)r[4] && Equal5134(value,(byte[])r[2]));
                    object[] put={address,new byte[]{(byte)(valid?72:85),0},0};
                    M512(1413).Invoke(reader,put);
                    Check((int)put[2]==written && Equal5134(bytes,new byte[]{17,72,0,19}));
                    Console.WriteLine("A05135 valid="+valid+" read="+ok+" count="+r[4]+" write="+result+" count="+written);
                    F(1495).SetValue(reader,IntPtr.Zero);
                }
                // Um byte pode fazer o valor parecer completo. Recusar mesmo com sucesso.
                object[] shortWrite={self.Handle,address,new byte[]{85,0},(uint)1,IntPtr.Zero};
                int code=(int)M512(1418).Invoke(null,shortWrite);
                Check(code!=0 && (IntPtr)shortWrite[4]==new IntPtr(1) && bytes[1]==85);
                Check(!Accept5135(code!=0,((IntPtr)shortWrite[4]).ToInt32()));
                object[] shortRead={self.Handle,address,new byte[2],1,0};
                bool success=(bool)M512(1417).Invoke(null,shortRead);
                Check(success && (int)shortRead[4]==1 && !Accept5135(success,(int)shortRead[4]));
                object[] back={self.Handle,address,new byte[]{72,0},(uint)2,IntPtr.Zero};
                int restored=(int)M512(1418).Invoke(null,back);
                Check(Accept5135(restored!=0,((IntPtr)back[4]).ToInt32()));
                Check(Equal5134(bytes,new byte[]{17,72,0,19}));
                Console.WriteLine("A05135_NATIVE_OK shortRead=1 shortWrite=1 restored=72");
            }
        } finally {pin.Free();mod=previous;}
    }
}
