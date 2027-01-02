public static partial class Auditoria052 {
    static int Group57(int i) {
        if(i<2)return -1;
        if(i<10)return 4;
        if(i<30)return new int[]{9,10,11,12,-1,-1,-1,13,14,-1,-1,-1,-1,-1,-1,3,3,8,7,-1}[i-10];
        if(i<55)return 6;
        if(i<109)return 5;
        return new int[]{0,0,1,2}[i-109];
    }
    public static void Run057(byte[] pilot,byte[] lab,byte[] values) {
        SelectImage(pilot,"0350f5dce21d596a78ecc6c2f7a2c418bfb101f6d53cb21eab2bd05e676b8d98");
        Console.WriteLine("JIT_OK RID1085 v9");
        SelectImage(lab,"3207a01f49448c9418dc823010f861243492e361c72898946ac59ccf1832dac4");
        Cases56();
        SelectImage(values,"dd5ec56c6ceae21b59a742ac162a3c0f558b3077efcf7d014bf4c51194a881db");
        mod.ResolveMethod(0x060002ef).Invoke(null,new object[]{64});
        Put(null,764,100);Put(null,868,32);Put(null,869,20);
        MethodBase click=mod.ResolveMethod(0x0600043d);
        object panel=Blank(click.DeclaringType);
        Put(panel,1067,10);Put(panel,1068,Player(10,10,10));
        for(int n=-4;n<15;n++) {
            int mask=n<0?new int[]{21845,10922,32767,0}[n+4]:1<<n;
            int[] log=new int[800];
            Put(null,669,log);Put(null,1272,0);Put(null,1375,0);Put(null,1377,0);
            using(ListBox list=new ListBox())
            using(CheckedListBox options=new CheckedListBox()) {
                Put(panel,1072,list);Put(panel,1077,options);
                foreach(int k in new[]{20,30,40})
                    list.Items.Add(Activator.CreateInstance(mod.ResolveType(0x1b000004),new object[]{k,"D"+k}));
                for(int i=0;i<15;i++)options.Items.Add(i.ToString(),(mask&(1<<i))!=0);
                click.Invoke(panel,new object[]{null,EventArgs.Empty});
                Check(Read(1272)==678 && Read(1375)==1);
                for(int j=0;j<339;j++) {
                    int i=j%113, target=20+10*(j/113), g=Group57(i);
                    bool excluded=g>=0 && (mask&(1<<g))!=0;
                    int expected=(excluded?target:10)+i;
                    if(i==18)expected=excluded?target+1:10;
                    if(log[2*j+1]!=expected)
                        throw new Exception("A057 mask="+mask+" j="+j+" expected="+expected+" got="+log[2*j+1]);
                }
                if(n==14) {
                    list.Items.Clear();Put(null,1272,0);
                    try {click.Invoke(panel,new object[]{null,EventArgs.Empty});throw new Exception("Missing veto");}
                    catch(TargetInvocationException e) {
                        string first=mod.ResolveString(0x70009532);
                        Console.WriteLine("A057 details="+e.InnerException.Message);
                        Check((string)Get(null,963)==first && Read(1272)==0);
                        Check(e.InnerException.Message=="Message: "+first+" - "+mod.Assembly.GetName().Name+" - ");
                    }
                }
            }
        }
        Console.WriteLine("A057_CLR_X86_OK cases=35 masks=19 values=6441 messages=2");
    }
}
