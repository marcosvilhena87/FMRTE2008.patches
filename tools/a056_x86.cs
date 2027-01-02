public static partial class Auditoria052 {
    static int total56;
    static void Click56(object panel, int[] keys, int mask, int count, Type failure,
                        int weight, int capacity, bool zero) {
        int[] log=new int[capacity];
        Put(null,669,log); Put(null,1272,0); Put(null,1376,zero?1:0);
        Put(null,1375,0); Put(null,1377,weight-10);
        object src=Get(panel,1068), c=Get(src,739), l=Get(src,740), rel=Get(src,743);
        using(ListBox list=new ListBox())
        using(CheckedListBox options=new CheckedListBox()) {
            Put(panel,1072,list);Put(panel,1077,options);
            foreach(int k in keys)
                list.Items.Add(Activator.CreateInstance(mod.ResolveType(0x1b000004),new object[]{k,"D"+k}));
            for(int i=0;i<15;i++)options.Items.Add(i.ToString(),(mask&(1<<i))!=0);
            Type error=null;
            try {mod.ResolveMethod(0x0600043d).Invoke(panel,new object[]{null,EventArgs.Empty});}
            catch(TargetInvocationException e) {
                error=e.InnerException.GetType();
                if(error==typeof(InvalidOperationException) &&
                   e.InnerException.Message!=mod.ResolveString(0x70009532))throw;
            }
            int attempts=Read(1272)/2, loads=Read(1375), hits=0;
            for(int j=0;j<attempts;j++) {
                int addr=log[j*2];
                if(addr>=120 && addr<=150) {
                    int target=keys[hits++];
                    Check(addr==100+target);
                    Check(log[j*2+1]==((mask&16384)==0?weight:target+weight-9));
                }
            }
            Console.WriteLine("A056 keys="+string.Join(",",keys)+" mask="+mask+" sourceLoads="+loads+
                " attempts="+attempts+" weights="+hits+" zero="+zero+" error="+(error==null?"none":error.Name));
            Check(error==failure && attempts==count);
            if(count>0)Check(loads==1 && hits==count/113);
            Check(Get(panel,1068)==src && Get(src,739)==c && Get(src,740)==l && Get(src,743)==rel);
            Check(Convert.ToInt32(Get(src,729))==10 && Convert.ToInt32(Get(Get(src,737),712))==10);
            total56++;
        }
    }
    public static void Run056(byte[] pilot,byte[] lab) {
        SelectImage(pilot,"254a743d7d50a6237abec1b858af07a366e3d9f7145aa4f1d7d3df1af171cd67");
        Console.WriteLine("JIT_OK RID1085 v8");
        SelectImage(lab,"01cb4366ebf144c979e1ed92bb8ac28451f636378de37720223ad5935561a34d");
        Cases56();
    }
    static void Cases56() {
        mod.ResolveMethod(0x060002ef).Invoke(null,new object[]{64});
        Put(null,764,100);Put(null,868,32);Put(null,869,20);
        object panel=Blank(mod.ResolveMethod(0x0600043d).DeclaringType);
        Put(panel,1067,10);Put(panel,1068,Player(10,10,10));
        total56=0;
        foreach(int[] keys in new int[][]{new int[0],new[]{20,-1},new[]{20,64},new[]{20,0},
                 new[]{20,10},new[]{20,12},new[]{20,20},new[]{20,21},new[]{20,22},new[]{20,30,20}})
            Click56(panel,keys,0,0,typeof(InvalidOperationException),10,800,false);
        // Origem removida, fora da lista, ponteiro obsoleto ou ID obsoleto.
        foreach(int index in new int[]{-1,64,0,11}) {
            Put(panel,1067,index);
            Click56(panel,new[]{20},0,0,typeof(InvalidOperationException),10,800,false);
        }
        Put(panel,1067,10);
        Put(Get(panel,1068),734,999);
        Click56(panel,new[]{20},0,0,typeof(InvalidOperationException),10,800,false);
        Put(Get(panel,1068),734,10);
        int[] batch={20,30,40};
        Click56(panel,batch,0,339,null,10,800,false);
        Click56(panel,batch,32767,339,null,10,800,false);
        for(int i=0;i<15;i++)Click56(panel,batch,1<<i,339,null,10,800,false);
        Click56(panel,batch,0,339,null,15,800,false);
        Click56(panel,batch,0,118,typeof(IndexOutOfRangeException),10,236,false);
        Click56(panel,batch,0,339,null,10,800,true);
        Check(total56==35);
        Console.WriteLine("A056_CLR_X86_OK cases="+total56);
    }
}
