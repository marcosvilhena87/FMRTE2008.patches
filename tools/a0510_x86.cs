public static partial class Auditoria052 {
    const int Table510=65536;
    static int runs510;
    static int Root510(int index) {return 70000+index*512;}
    static void Seed510(int[] bank,int index,bool hybrid,int id,int weight) {
        int root=Root510(index), person=root+(hybrid?292:236);
        bank[Table510+4*index]=root;
        bank[root]=hybrid?0x015ea0d4:0x015ab414;
        bank[person]=hybrid?0x015e9cdc:0x015ab12c;
        bank[person+20]=id;
        bank[root+28]=weight;
        bank[root+48]=991;
        bank[person+48]=992;
    }
    static void Trial510(int[] bank,int fail,int delta,bool accept,int[] ids,int[] types) {
        int[] before=(int[])bank.Clone();
        Put(null,669,bank);Put(null,1272,fail);Put(null,1376,delta);
        object panel=Blank(mod.ResolveMethod(0x0600043d).DeclaringType);
        object src=Player(Root510(1),ids[0],85);
        Put(panel,1067,1);Put(panel,1068,src);
        using(ListBox list=new ListBox()) {
            Put(panel,1072,list);
            for(int k=2;k<=4;k++)
                list.Items.Add(Activator.CreateInstance(mod.ResolveType(0x1b000004),new object[]{k,"D"+k}));
            bool rejected=false;
            try {mod.ResolveMethod(0x0600043d).Invoke(panel,new object[]{null,EventArgs.Empty});}
            catch(TargetInvocationException e) {
                if(!(e.InnerException is InvalidOperationException))throw;
                rejected=true;
            }
            if(rejected==accept)throw new Exception("A0510 unexpected result case="+runs510+" fail="+fail);
            Check(Get(panel,1068)==src && list.Items.Count==(accept?4:3));
            if(accept) {
                object[] batch=(object[])list.Items[3];
                Check(batch.Length==4);
                for(int j=0;j<4;j++) {
                    object p=batch[j], info=Get(p,737);
                    int root=Root510(j+1);
                    Check(Convert.ToInt32(Get(p,744))==types[j] && Convert.ToInt32(Get(info,724))==types[j]);
                    Check(Convert.ToInt32(Get(p,729))==root && Convert.ToInt32(Get(p,734))==ids[j]);
                    Check(Convert.ToInt32(Get(info,703))==root+292*types[j]);
                    Check(Convert.ToInt32(Get(info,712))==85-j);
                }
            }
        }
        Check(Read(1272)==(Read(866)==0?fail:Read(866)));
        for(int j=0;j<bank.Length;j++)Check(bank[j]==before[j]);
        runs510++;
    }
    public static void Run0510(byte[] image) {
        SelectImage(image,"33c4dd1d6e9a24dc2dd18649e62ae078fda687b2866774f77cc22a02cecf6385");
        mod.ResolveMethod(0x060002ef).Invoke(null,new object[]{8});
        Put(null,745,Table510);Put(null,764,28);Put(null,1293,-264);
        int[] ids={2111614,2882,3100,4100};
        int[] bank=new int[74000];
        runs510=0;
        for(int mask=0;mask<16;mask++) {
            int[] types=new int[4];
            Array.Clear(bank,0,bank.Length);
            for(int j=0;j<4;j++) {
                types[j]=(mask>>j)&1;
                Seed510(bank,j+1,types[j]==1,ids[j],85-j);
            }
            Trial510(bank,-1,0,true,ids,types);
            if(mask!=10)continue;
            for(int k=1;k<=4;k++) {
                int o=Root510(k),p=o+(types[k-1]==1?292:236);
                foreach(int a in new[]{Table510+4*k,o,p,p+20,o+28})
                    Trial510(bank,a,0,false,ids,types);
                foreach(int a in new[]{o,p,p+20,o+28}) {
                    Put(null,866,a);
                    Trial510(bank,-1,0,false,ids,types);
                    Put(null,866,0);
                }
                foreach(int a in new[]{Table510+4*k,o,p,p+20}) {
                    int save=bank[a];bank[a]=0;
                    Trial510(bank,-1,0,false,ids,types);
                    bank[a]=save;
                }
                int tag=bank[p];bank[p]=types[k-1]==1?0x015ab12c:0x015e9cdc;
                Trial510(bank,-1,0,false,ids,types);bank[p]=tag;
                foreach(int a in new[]{o+48,p+48})Trial510(bank,a,0,true,ids,types);
            }
            foreach(int d in new[]{-4,-1,1})Trial510(bank,-1,d,false,ids,types);
            int slot=Table510+16;
            foreach(int bad in new[]{-1,12,Root510(4)+1,Root510(2)}) {
                bank[slot]=bad;Trial510(bank,-1,0,false,ids,types);
            }
            bank[slot]=Root510(4);
            bank[Root510(4)+312]=ids[0];
            Trial510(bank,-1,0,false,ids,types);
        }
        Check(runs510==88);
        int reads=0;
        foreach(int rid in new[]{598,599}) {
            int width=rid==598?2:4;
            int addr=Root510(1)+28;
            foreach(int d in new[]{0,-width,-1,1}) {
                Put(null,1272,-1);Put(null,1376,d);
                try {
                    object v=mod.ResolveMethod(0x06000000+rid).Invoke(null,new object[]{addr});
                    Check(d==0 && Convert.ToInt32(v)==85);
                } catch(TargetInvocationException e) {
                    if(d==0 || !(e.InnerException is InvalidOperationException))throw;
                }
                reads++;
            }
        }
        Console.WriteLine("A0510_CLR_X86_OK profiles=16 batches="+runs510+" reads="+reads);
    }
}
