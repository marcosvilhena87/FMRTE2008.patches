public static partial class Auditoria052 {
    static int Read(int n) {return System.Convert.ToInt32(Get(null,n));}
    static void Reset() {
        foreach (int r in new int[]{866,867,870,1272,1375,1376,1377}) Put(null,r,0);
        foreach (int r in new int[]{397,399,387,396,392,393,394,395,391,390,389,388,383}) Put(null,r,0);
    }
    static void SelectImage(byte[] image,string expected) {
        Check(System.IntPtr.Size==4);
        string sha=System.BitConverter.ToString(System.Security.Cryptography.SHA256.Create().ComputeHash(image)).Replace("-","").ToLowerInvariant();
        Check(sha==expected);
        mod=System.Reflection.Assembly.Load(image).ManifestModule;
        foreach (int r in new int[]{1085,749,357,364,602,603,604,605})
            System.Runtime.CompilerServices.RuntimeHelpers.PrepareMethod(mod.ResolveMethod(0x06000000+r).MethodHandle);
        Reset();
    }
    static void Positive(int state,bool shortWrite) {
        Reset();
        object src=Player(10000,11,85);
        Put(Get(src,739),366,1000);Put(Get(src,740),366,2000);
        if((state&1)==0)Put(src,739,null);
        if((state&2)==0)Put(src,740,null);
        Put(null,1377,shortWrite?1:0);
        mod.ResolveMethod(0x060002ed).Invoke(src,null);
        int a=(state&1)*12,b=(state>>1)*6;
        Check(Read(866)==1 && Read(870)==1 && Read(1272)==a+b && Read(1375)==a*1000+b*2000);
        System.Console.WriteLine("CONTROL state="+state+" short="+shortWrite+" calls="+Read(1272)+" sum="+Read(1375));
    }
    static void Batch(int fail,bool mutant) {
        Reset();
        var m=mod.ResolveMethod(0x0600043d);
        object panel=Blank(m.DeclaringType),src=Player(10000,11,85);
        object sc=Get(src,739),sl=Get(src,740),sr=Get(src,743);
        Put(sc,366,1000);Put(sl,366,2000);
        Put(panel,1067,42);
        if(fail!=0)Put(null,fail,2);
        int ok=0;
        using(var list=new System.Windows.Forms.ListBox())
        using(var options=new System.Windows.Forms.CheckedListBox()) {
            Put(panel,1072,list); Put(panel,1077,options);
            for(int i=0;i<15;i++)options.Items.Add(i.ToString(),false);
            for(int k=0;k<3;k++) {
                int ptr=20000+k*10000;
                object dst=Player(ptr,12+k,72), work=Player(10000,11,85);
                Put(work,739,sc);Put(work,740,sl);Put(work,743,sr);
                object dc=Get(dst,739),dl=Get(dst,740),dr=Get(dst,743);
                Put(dc,366,3000);Put(dl,366,4000);
                Put(panel,1068,work);
                list.Items.Clear();
                list.Items.Add(System.Activator.CreateInstance(mod.ResolveType(0x1b000004),new object[]{ptr,"Teste"}));
                options.SetItemChecked(14,k==1);
                bool stopped=false;
                try {m.Invoke(panel,new object[]{dst,System.EventArgs.Empty});}
                catch(System.Reflection.TargetInvocationException e) {
                    if(fail==0 || k!=1 || !(e.InnerException is System.InvalidOperationException)
                        || e.InnerException.Message!=mod.ResolveString(0x70009532))throw;
                    stopped=true;
                }
                Check(Get(dst,739)==dc && Get(dst,740)==dl && Get(dst,743)==dr);
                Check(Get(src,739)==sc && Get(src,740)==sl && Get(src,743)==sr);
                Check(Get(work,743)==dr && System.Convert.ToInt32(Get(work,729))==ptr);
                Check(System.Convert.ToInt32(Get(Get(work,737),712))==(k==1?72:85));
                Check(System.Convert.ToInt32(Get(Get(src,737),712))==85);
                Check(System.Convert.ToInt32(Get(Get(dst,737),712))==72);
                Check(Get(work,739)==(mutant?sc:null) && Get(work,740)==(mutant?sl:null));
                if(stopped)break;
                ok++;
            }
        }
        Check(ok==(fail==0?3:1) && Read(866)==(fail==0?3:2) && Read(870)==ok);
        Check(Read(1272)==(mutant?54:0) && Read(1375)==(mutant?72000:0));
        System.Console.WriteLine("BATCH fault="+fail+" mutant="+mutant+" started="+Read(866)+" completed="+ok+" attempts="+Read(1272));
    }
    static void Sequence(int fault) {
        Reset();
        var m=mod.ResolveMethod(0x0600043d);
        object panel=Blank(m.DeclaringType),src=Player(10000,11,85);
        object[] items=new object[7], dc=new object[4], dl=new object[4];
        object sc=Get(src,739), sl=Get(src,740), sr=Get(src,743);
        Put(panel,1067,42);Put(panel,1068,src);
        if(fault==867 || fault==1376)Put(null,fault,2);
        using(var list=new System.Windows.Forms.ListBox())
        using(var options=new System.Windows.Forms.CheckedListBox()) {
            Put(panel,1072,list);Put(panel,1077,options);
            for(int i=0;i<15;i++)options.Items.Add(i.ToString(),false);
            for(int k=1;k<=3;k++) {
                object dst=Player(k,20+k,72), work=Player(10000,11,85);
                items[k]=dst;items[k+3]=work;
                dc[k]=Get(dst,739);dl[k]=Get(dst,740);
                Put(work,739,sc);Put(work,740,sl);Put(work,743,sr);
                list.Items.Add(System.Activator.CreateInstance(mod.ResolveType(0x1b000004),new object[]{k,"D"+k}));
            }
            if(fault==734)Put(items[5],734,99);
            bool stopped=false;
            try {m.Invoke(panel,new object[]{new System.Collections.ArrayList(items),EventArgs.Empty});}
            catch(System.Reflection.TargetInvocationException e) {
                if(!(e.InnerException is System.InvalidOperationException) ||
                     e.InnerException.Message!=mod.ResolveString(0x70009532))throw;
                stopped=true;
            }
            Check(stopped==(fault!=0));
            int touched=fault==0?3:(fault==734?1:2);
            Check(Read(866)==touched && Read(870)==(fault==0?3:1) && Read(1272)==0);
            for(int k=1;k<=3;k++) {
                object dst=items[k],work=items[k+3];
                Check(Get(dst,739)==dc[k] && Get(dst,740)==dl[k]);
                Check(Get(work,743)==(k<=touched?Get(dst,743):sr));
                Check(Get(work,739)==(k<=touched?null:sc) && Get(work,740)==(k<=touched?null:sl));
                Check(System.Convert.ToInt32(Get(work,729))==(k<=touched?k:10000));
            }
            Check(Get(src,739)==sc && Get(src,740)==sl && Get(src,743)==sr);
            Check(System.Convert.ToInt32(Get(src,729))==10000);
            System.Console.WriteLine("SINGLE_EVENT fault="+fault+" started="+Read(866)+" completed="+Read(870)+" attempts="+Read(1272));
        }
    }
    public static void Run054(byte[] lab, byte[] control, byte[] sequence) {
        SelectImage(lab,"01b0e19da075334c82dc74b099133c0c663dd460332406116915c9e7cbf7b9f7");
        for(int i=0;i<4;i++)Positive(i,false);
        Positive(3,true);
        Reset();
        Run(lab,true);
        Check(Read(866)==17 && Read(870)==17 && Read(1272)==0);
        System.Console.WriteLine("A054 exclusions=15 vetoes=5 saves=17 attempts=0");
        Batch(0,false);Batch(867,false);Batch(1376,false);
        SelectImage(control,"b0316a5bbd893a6e28fc0848e114cbea3a6ff2d635c97e4f8f11be976c67b8fc");
        Batch(0,true);
        SelectImage(sequence,"3172b7a9c1011844dcfbc2467e7040286c317a07cd2180e99fec5cc26bf332c4");
        Sequence(0);Sequence(734);Sequence(867);Sequence(1376);
        System.Console.WriteLine("A054_CLR_X86_OK");
    }
}
