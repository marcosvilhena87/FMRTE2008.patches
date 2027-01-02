public static partial class Auditoria052 {
    static int cases58;
    static void Batch58(int mask,int ok,int count,int conflict,int drift,int attempts,bool fail,bool equal) {
        int source=10;
        Reset();
        int[] bank=new int[512];
        bank[109]=10;bank[120]=21;bank[130]=31;bank[140]=41;
        if(conflict!=0)bank[conflict]++;
        int[] before=(int[])bank.Clone();
        Put(null,669,bank);Put(null,1272,ok);Put(null,1376,count);
        Put(null,867,drift);Put(null,1377,source-10);
        object panel=Blank(mod.ResolveMethod(0x0600043d).DeclaringType);
        object src=Player(10,10,10);
        Put(panel,1067,10);Put(panel,1068,src);
        bool caught=false;
        using(ListBox list=new ListBox())
        using(CheckedListBox options=new CheckedListBox()) {
            Put(panel,1072,list);Put(panel,1077,options);
            foreach(int k in equal?new[]{9,20,30}:new[]{20,30,40})
                list.Items.Add(Activator.CreateInstance(mod.ResolveType(0x1b000004),new object[]{k,"D"+k}));
            for(int i=0;i<15;i++)options.Items.Add(i.ToString(),(mask&(1<<i))!=0);
            try {mod.ResolveMethod(0x0600043d).Invoke(panel,new object[]{null,EventArgs.Empty});}
            catch(TargetInvocationException e) {
                if(!(e.InnerException is InvalidOperationException))throw;
                caught=true;
            }
        }
        Console.WriteLine("A058 mask="+mask+" success="+ok+" bytes="+count+" conflict="+conflict+
            " equal="+equal+" last="+Read(870)+" drift="+drift+" attempts="+Read(866)+" interrupted="+caught);
        Check(caught==fail && Read(866)==attempts && Read(1375)==1);
        int confirmed=fail && conflict==0?0:attempts;
        Check(Read(870)==(confirmed==0?0:110+10*confirmed));
        Check(Get(panel,1068)==src && Convert.ToInt32(Get(Get(src,737),712))==10);
        for(int i=0;i<attempts;i++)before[120+10*i]=source+drift;
        for(int i=0;i<bank.Length;i++)Check(bank[i]==before[i]);
        cases58++;
    }
    public static void Run058(byte[] image) {
        SelectImage(image,"f3e805006737bc06f98815068bd2dfa8c910479fbb8b454a1a9d3789e7ffa430");
        mod.ResolveMethod(0x060002ef).Invoke(null,new object[]{64});
        Put(null,764,100);
        foreach(int rid in new[]{1412,1413}) {
            MethodBase m=mod.ResolveMethod(0x06000000+rid);
            foreach(int ok in new[]{0,1})
            foreach(int size in new[]{0,1,2,4,8}) {
                Put(null,1272,ok);Put(null,1376,size);
                object[] args={IntPtr.Zero,new byte[2],0};
                m.Invoke(Blank(m.DeclaringType),args);
                Check((int)args[2]==(ok==0?-1:size));
            }
        }
        cases58=0;
        foreach(int mask in new[]{0,16383,16384,32767})
            Batch58(mask,1,2,0,0,(mask&16384)==0?3:0,false,false);
        for(int i=0;i<15;i++)Batch58(1<<i,1,2,0,0,i==14?0:3,false,false);
        foreach(int size in new[]{0,1,3})Batch58(0,1,size,0,0,1,true,false);
        Batch58(0,0,2,0,0,1,true,false);
        Batch58(0,1,2,0,1,1,true,false);
        Batch58(0,1,2,120,0,0,true,false);
        Batch58(0,1,2,130,0,1,true,false);
        Batch58(0,1,2,140,0,2,true,false);
        Batch58(32767,0,0,120,0,0,false,false);
        Batch58(0,1,2,0,0,2,false,true);
        Check(cases58==29);
        Console.WriteLine("A058_CLR_X86_OK wrappers=20 batches="+cases58);
    }
}
