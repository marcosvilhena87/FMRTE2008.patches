public static partial class Auditoria052 {
    static void Event55(object panel, int mask, int[] keys, int count, int expectedWeight,
                        bool shortWrite, int limit, System.Type error) {
        var method=mod.ResolveMethod(0x0600043d);
        int[] log = new int[limit];
        Put(null,669,log); Put(null,1272,0); Put(null,1376,shortWrite?1:0);
        object current=Get(panel,1068), relations=Get(current,743);
        using(var list=new System.Windows.Forms.ListBox())
        using(var options=new System.Windows.Forms.CheckedListBox()) {
            Put(panel,1072,list); Put(panel,1077,options);
            foreach(int k in keys)list.Items.Add(System.Activator.CreateInstance(
                mod.ResolveType(0x1b000004),new object[]{k,"D"+k}));
            for(int i=0;i<15;i++) options.Items.Add(i.ToString(),(mask&(1<<i))!=0);
            System.Type actual=null;
            try {method.Invoke(panel,new object[]{null,System.EventArgs.Empty});}
            catch(System.Reflection.TargetInvocationException e) {actual=e.InnerException.GetType();}
            int total=Read(1272)/2,weights=0;
            for(int i=0;i<total;i++)
                if(log[2*i]==120) {
                    weights++;
                    Check(log[2*i+1]==expectedWeight);
                }
            Console.WriteLine("AUDIT55 keys="+string.Join(",",keys)+" mask="+mask+
                " short="+shortWrite+" attempts="+total+" weights="+weights+" verifiedWeight="+expectedWeight+
                " error="+(actual==null?"none":actual.Name));
            Check(actual==error && count==total && weights==(expectedWeight<0?0:(count==226?2:1)));
            Check(Get(panel,1068)==current && Get(current,743)==relations);
            Check(Convert.ToInt32(Get(current,729))==10 && Convert.ToInt32(Get(Get(current,737),712))==10);
        }
    }
    public static void Run055(byte[] image) {
        SelectImage(image,"2b0444bcc376cbe4275179c7812c43785d157e4b2ae07fbda79206255040e2ef");
        Put(null,764,100);Put(null,868,32);Put(null,869,20);
        object panel=Blank(mod.ResolveMethod(0x0600043d).DeclaringType);
        Put(panel,1067,42); Put(panel,1068,Player(10,10,10));
        int[] one={20};
        Event55(panel,0,one,113,10,false,700,null);
        Event55(panel,32767,one,113,20,false,700,null);
        Event55(panel,0,one,113,10,false,700,null);
        Put(null,1377,5);
        Event55(panel,0,one,113,15,false,700,null);
        Put(null,1377,0);
        Event55(panel,32767,one,113,20,true,700,null);
        Event55(panel,0,new int[]{},0,-1,false,700,null);
        foreach(int k in new int[]{-1,0,42,10})
            Event55(panel,0,new int[]{k},0,-1,false,700,typeof(NullReferenceException));
        Event55(panel,0,new int[]{20,10,30},113,10,false,700,typeof(NullReferenceException));
        Event55(panel,0,new int[]{20,20},226,10,false,700,null);
        Event55(panel,0,new int[]{20,30,40},118,10,false,236,typeof(IndexOutOfRangeException));
        Put(null,866,1);Put(null,867,1);
        Event55(panel,32767,one,111,20,false,700,null);
        Console.WriteLine("A055_CLR_X86_OK");
    }
}
