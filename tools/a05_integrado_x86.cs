public static partial class Auditoria052 {
    static void Click17(object panel,int[] keys,int mask,int fail,int expected,bool veto) {
        object src=Get(panel,1068),full=Get(src,739),loan=Get(src,740),rel=Get(src,743);
        Put(null,1272,0);Put(null,1376,fail);
        using(ListBox list=new ListBox())
        using(CheckedListBox options=new CheckedListBox()) {
            Put(panel,1072,list);Put(panel,1077,options);
            foreach(int k in keys)
                list.Items.Add(Activator.CreateInstance(mod.ResolveType(0x1b000004),new object[]{k,"D"+k}));
            for(int i=0;i<15;i++)options.Items.Add(i.ToString(),(mask&(1<<i))!=0);
            bool failed=false;var snapshot=new System.Collections.ArrayList();
            try {mod.ResolveMethod(0x0600043d).Invoke(panel,new object[]{snapshot,EventArgs.Empty});}
            catch(TargetInvocationException ex){
                if(!(ex.InnerException is InvalidOperationException))throw;
                failed=true;
                if(veto)Check(ex.InnerException.Message==mod.ResolveString(0x70009532));
                if(fail!=0){
                    Console.WriteLine("A034 caught "+ex.InnerException.TargetSite);
                    Check(ex.InnerException.StackTrace.Contains("WriteProcessMemory"));
                }
            }
            Console.WriteLine("A034 mask="+mask+" fail="+fail+" writes="+Read(1272)+" expected="+expected);
            Check(failed==(veto || fail!=0) && Read(1272)==expected);
            if(!failed){
                object[] batch=(object[])snapshot[0];
                Check(batch.Length==3 && batch[0]!=src && Get(batch[0],743)==Get(batch[2],743));
                foreach(int f in new[]{739,740}){
                    Check((Get(batch[0],f)==null)==(expected==226));
                    Check(Get(batch[1],f)!=null && Get(batch[2],f)!=null);
                    Check(Get(batch[1],f)!=Get(batch[2],f) && Get(batch[1],f)!=Get(src,f) && Get(batch[2],f)!=Get(src,f));
                }
                for(int i=1;i<=2;i++)Check(Convert.ToInt32(Get(batch[i],729))==keys[i-1]);
            }else Check(snapshot.Count==0);
            Check(Get(panel,1068)==src && Get(src,739)==full && Get(src,740)==loan && Get(src,743)==rel);
            Check(Convert.ToInt32(Get(src,729))==10 && Convert.ToInt32(Get(src,734))==10);
        }
    }
    public static void Run034(byte[] pilot,byte[] fixture,byte[] mutant){
        SelectImage(pilot,"d64018b1914c9a465730d22fe14e7cea9f3b6b3be5185ab4415cff4d4b0a573f");
        using(var self=System.Diagnostics.Process.GetCurrentProcess()){
            foreach(bool control in new[]{false,true}){
                if(control)SelectImage(mutant,"c651e00c64b5be9fbe6d3e7a68444a697a1851ce2ca83c1d46ecc7faf9517efe");
                else SelectImage(fixture,"5030c0b2f46f8c4bb4dfec32d2c5ee4b5fa658c47715b292c0ce0eb85d7a0e02");
                Put(null,667,self);
                mod.ResolveMethod(0x060002ef).Invoke(null,new object[]{64});
                Put(null,764,100);Put(null,868,32);Put(null,869,20);
                object panel=Blank(mod.ResolveMethod(0x0600043d).DeclaringType);
                Put(panel,1067,10);Put(panel,1068,Player(10,10,10));
                int[] keys={20,30};
                if(control){Click17(panel,keys,0,0,262,false);continue;}
                for(int state=0;state<4;state++){
                    object src=Player(10,10,10);
                    if((state&1)==0)Put(src,739,null);
                    if((state&2)==0)Put(src,740,null);
                    Put(null,1272,0);
                    mod.ResolveMethod(0x060002ed).Invoke(src,null);
                    Console.WriteLine("A034 direct="+state+" writes="+Read(1272));
                    Check(Read(1272)==113+(state&1)*12+(state>>1)*6);
                }
                foreach(int[] bad in new[]{new[]{20,10},new[]{20,20},new[]{20,21},new[]{20,22}})
                    Click17(panel,bad,0,0,0,true);
                for(int i=0;i<15;i++)Click17(panel,keys,1<<i,0,226,false);
                Click17(panel,keys,32767,0,226,false);
                foreach(int fail in new[]{1,113,118,226})Click17(panel,keys,0,fail,fail,false);
                Click17(panel,keys,0,0,226,false);
            }
        }
        Console.WriteLine("A034_OK direct=4 masks=17 veto=4 short=4 mutant=36");
    }
}
