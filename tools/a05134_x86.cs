public static partial class Auditoria052 {
    static string Hash5134(byte[] a) {
        using(var h=System.Security.Cryptography.SHA256.Create())
            return BitConverter.ToString(h.ComputeHash(a)).Replace("-","").ToLowerInvariant();
    }
    static bool Equal5134(byte[] a,byte[] b) {
        if(a.Length!=b.Length)return false;
        for(int i=0;i<a.Length;i++)if(a[i]!=b[i])return false;
        return true;
    }
    // Sem PID ou endereço de entrada. O único alvo é o peso na cópia fixada.
    static void Case5134(byte[] original,string test,string dir) {
        byte[] buffer=(byte[])original.Clone(),expected=(byte[])original.Clone();
        const int dest=444+28;
        expected[dest]=85;
        var pin=System.Runtime.InteropServices.GCHandle.Alloc(buffer,System.Runtime.InteropServices.GCHandleType.Pinned);
        try {
            int root=pin.AddrOfPinnedObject().ToInt32();
            int src=unchecked(root+28),dst=unchecked(root+dest);
            Func<int,short> read=delegate(int p) {
                Check(p==src || p==dst);
                return (short)M512(598).Invoke(null,new object[]{p});
            };
            Func<short,int> send=delegate(short v) {
                Check(v==72 || v==85);
                return (int)M512(604).Invoke(null,new object[]{dst,v});
            };
            Check(read(src)==85 && read(dst)==72 && Equal5134(buffer,original));
            int count=send(85);
            Check(count==2 && read(dst)==85 && Equal5134(buffer,expected));
            if(test=="normal")System.IO.File.WriteAllBytes(System.IO.Path.Combine(dir,"after.bin"),buffer);
            // O hospedeiro injeta retorno curto no primeiro envio para acionar
            // a compensação. "normal" é o controle de reversão solicitada.
            bool requested=test=="normal";
            int firstReport=requested?count:1;
            bool mustRecover=requested || firstReport!=2;
            // Falhas sintéticas externas aos corpos originais.
            int conflict=test=="source"?28:test=="full"?1397:test=="loan"?1481:
                test=="ban"?1348:test=="mac"?1196:test=="target"?dest:-1;
            if(conflict>=0)buffer[conflict]^=1;
            byte[] prior=(byte[])buffer.Clone();
            bool eligible=read(src)==85 && read(dst)==85 && Equal5134(buffer,expected);
            int repairs=0;
            bool confirmed=false;
            if(mustRecover && eligible && test!="cancel") {
                repairs++;
                int actual=send(72);
                int reported=test=="short"?1:test=="zero"?0:test=="long"?3:actual;
                if(test=="late")buffer[1348]^=1;
                short value=read(dst);
                bool verified=test!="unreadable" && value==72 && read(src)==85;
                confirmed=reported==2 && verified && Equal5134(buffer,original);
                Check(actual==2 && value==72);
            }
            Check(confirmed==(test=="normal" || test=="auto"));
            if(conflict>=0 || test=="cancel")Check(repairs==0 && Equal5134(buffer,prior));
            else {
                Check(repairs==1);
                if(test=="late")Check(buffer[1348]!=original[1348] && !confirmed);
                else Check(Equal5134(buffer,original));
            }
            if(confirmed)System.IO.File.WriteAllBytes(System.IO.Path.Combine(dir,"back.bin"),buffer);
            Console.WriteLine("A05134 case="+test+" repairs="+repairs+" confirmed="+confirmed);
        } finally {pin.Free();}
    }
    public static void Run05134(byte[] image,string dir) {
        Check(IntPtr.Size==4 && Hash5134(image)=="e7ba25394eb1f69fc73814a4cbe198a45a5681670f7472a07d9ba9f2a0b3fb07");
        byte[] data=System.IO.File.ReadAllBytes(System.IO.Path.Combine(dir,"in.bin"));
        Check(Hash5134(data)=="64ee08b0eb9591d53ae701b618eb0b59dc92543a82cfa7370b4b362e855b4551");
        Module previous=mod;
        using(var self=System.Diagnostics.Process.GetCurrentProcess()) {
            try {
                mod=Assembly.Load(image).ManifestModule;
                Put(null,667,self);
                Check(Object.ReferenceEquals(Get(null,667),self));
                foreach(string test in new[]{"normal","auto","source","target","full","loan","ban","mac",
                        "cancel","short","zero","long","unreadable","late"})
                    Case5134(data,test,dir);
                Console.WriteLine("A05134_ORIGINAL_OK cases=14");
            } finally {mod=previous;}
        }
    }
}
