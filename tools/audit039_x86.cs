public static partial class H02Test {
    static string Fingerprint(MethodBody body){
        if(body==null)return "-";
        string result=Convert.ToBase64String(body.GetILAsByteArray())+"|"+body.MaxStackSize+"|"+body.LocalSignatureMetadataToken+"|"+body.InitLocals;
        foreach(var e in body.ExceptionHandlingClauses)
            result+="|"+e.Flags+","+e.TryOffset+","+e.TryLength+","+e.HandlerOffset+","+e.HandlerLength+
                (e.Flags==ExceptionHandlingClauseOptions.Clause?e.CatchType.FullName:"");
        return result;
    }
    public static void Compare039(byte[] original,byte[] pilot){
        Module a=Assembly.Load(original).ManifestModule;
        Module b21=Assembly.Load(pilot).ManifestModule;
        var changed=new System.Collections.Generic.List<int>();
        int closed=0;
        for(int r=1;r<=1421;r++){
            var x=a.ResolveMethod(0x06000000+r);
            var y=b21.ResolveMethod(0x06000000+r);
            Check(x.ToString()==y.ToString() && x.DeclaringType.FullName==y.DeclaringType.FullName,"signature");
            var body=y.GetMethodBody();
            if(Fingerprint(x.GetMethodBody())==Fingerprint(body))continue;
            changed.Add(r);
            RuntimeHelpers.PrepareMethod(x.MethodHandle);
            RuntimeHelpers.PrepareMethod(y.MethodHandle);
            foreach(var eh in body.ExceptionHandlingClauses){
                int end=eh.HandlerOffset+eh.HandlerLength;
                byte[] il=body.GetILAsByteArray();
                if(eh.Flags==ExceptionHandlingClauseOptions.Finally && eh.HandlerLength>=6 &&
                   il[end-1]==0xdc && il[end-6]==0x6f && BitConverter.ToInt32(il,end-5)==0x06000582)closed++;
            }
        }
        Console.WriteLine("AUD039_CHANGED "+String.Join(",",changed)+" close="+closed);
        Check(changed.Count==30 && closed==21,"coverage");
    }
    public static void Probe039(byte[] pilot){
        using(var self=Process.GetCurrentProcess()){
            buf=Marshal.AllocHGlobal(2048);
            try{
                o=buf.ToInt32();b=o+1024;s=o+1536;
                Check(o>66000 && o<0x7ffff000,"buffer");
                Init21(pilot,self);
                for(int t=0;t<2;t++){
                    object a=Person21(t);
                    int slot=p+44;
                    int loaded=R(slot);
                    Set(a,725,s+256);
                    W(slot,s+64);
                    Check(R(slot)!=loaded,"external change");
                    var before=Snapshot();
                    // Entrada direta sem a conferência prévia de Edit21.
                    Invoke(a,749,false);Compare21(before,slot,s+256);
                    Console.WriteLine("AUD039_STALE profile="+t+" external_overwritten=true");
                }
                Init01(Isolate01(pilot),self);
                for(int t=0;t<2;t++)for(int state=0;state<4;state++){
                    object a=State01(t,state);
                    var before=Snapshot();
                    Invoke(a,747,false);Counts01(a,state);
                    M(718).Invoke(a,new object[]{false});M(720).Invoke(a,new object[]{false});
                    Counts01(a,0);Invoke(a,747,false);Counts01(a,state);Same(before);
                }
                Console.WriteLine("AUD039_CLINICAL reload=8");
            }finally{Marshal.FreeHGlobal(buf);}
        }
    }
    public static void Effects039(byte[] image){
        using(var self=Process.GetCurrentProcess()){
            buf=Marshal.AllocHGlobal(2048);
            try{
                o=buf.ToInt32();b=o+1024;s=o+1536;
                Check(o>66000 && o<0x7ffff000,"buffer");
                Init21(image,self);
                object a=State01(0,3);
                F(737).SetValue(a,Blank21(F(737).FieldType));
                M(718).Invoke(a,new object[]{false});M(720).Invoke(a,new object[]{false});
                Set(a,726,999);
                var before=Snapshot();
                Invoke(a,749,false);
                foreach(int off in new[]{280,288,316})Array.Copy(BitConverter.GetBytes(123),0,before,off,4);
                Same(before);
                Console.WriteLine("AUD039_GENERAL clinical_unchanged=true surname_ignored=true other_slots=3");
            }finally{Marshal.FreeHGlobal(buf);}
        }
    }
}
