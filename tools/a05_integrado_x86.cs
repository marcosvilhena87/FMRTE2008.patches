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
            bool failed=false;
            try {mod.ResolveMethod(0x0600043d).Invoke(panel,new object[]{null,EventArgs.Empty});}
            catch(TargetInvocationException ex){
                if(!(ex.InnerException is InvalidOperationException))throw;
                failed=true;
                if(veto)Check(ex.InnerException.Message==mod.ResolveString(0x70009532));
                if(fail!=0)Check(ex.InnerException.TargetSite.DeclaringType==mod.ResolveMethod(0x06000585).DeclaringType);
            }
            Console.WriteLine("A034 mask="+mask+" fail="+fail+" writes="+Read(1272)+" expected="+expected);
            Check(failed==(veto || fail!=0) && Read(1272)==expected);
            Check(Get(panel,1068)==src && Get(src,739)==full && Get(src,740)==loan && Get(src,743)==rel);
            Check(Convert.ToInt32(Get(src,729))==10 && Convert.ToInt32(Get(src,734))==10);
        }
    }
    public static void Run034(byte[] pilot,byte[] fixture,byte[] mutant){
        SelectImage(pilot,"d64018b1914c9a465730d22fe14e7cea9f3b6b3be5185ab4415cff4d4b0a573f");
        using(var self=System.Diagnostics.Process.GetCurrentProcess()){
            foreach(bool control in new[]{false,true}){
                if(control)SelectImage(mutant,"242321b822464b7c659f1a91b9cac3d72e1732dc34bddf3b0c9db026cb52532c");
                else SelectImage(fixture,"1f2a1f2b45ff426b8a94cd302ff01feb6d587506f8a1529a8e22684a5bc17bbc");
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
