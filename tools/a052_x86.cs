using System;
using System.Reflection;
using System.Runtime.Serialization;
using System.Windows.Forms;

public static class Auditoria052 {
    static Module mod;
    static FieldInfo F(int r) {return mod.ResolveField(0x04000000+r);}
    static object Get(object o,int r) {return F(r).GetValue(o);}
    static void Put(object o,int r,object v) {
        FieldInfo f=F(r);
        f.SetValue(o,f.FieldType.IsValueType?Convert.ChangeType(v,f.FieldType):v);
    }
    static object Blank(Type t) {
        object o=FormatterServices.GetUninitializedObject(t);
        GC.SuppressFinalize(o);
        return o;
    }
    static object Player(int ptr,int id,int peso) {
        object p=Blank(F(1068).FieldType);
        Put(p,729,ptr); Put(p,734,id);
        foreach(int f in new int[]{737,738,739,740,741,742})
            Put(p,f,Blank(F(f).FieldType));
        Put(Get(p,737),712,peso);
        Put(Get(p,737),703,ptr+10); Put(Get(p,738),694,ptr+20);
        Put(Get(p,741),871,ptr+30); Put(Get(p,742),897,ptr+40);
        return p;
    }
    static void Check(bool value) {if(!value)throw new InvalidOperationException("PT-A05.2");}
    static void Trial(int key,int id,int mask,bool refuse) {
        MethodInfo m=(MethodInfo)mod.ResolveMethod(0x0600043d);
        object panel=Blank(m.DeclaringType), work=Player(10000,11,85), dst=Player(key,id,72);
        object contract=Get(dst,739),loan=Get(dst,740);
        Put(panel,1067,42);Put(panel,1068,work);
        using(ListBox list=new ListBox())
        using(CheckedListBox options=new CheckedListBox()) {
            Put(panel,1072,list);Put(panel,1077,options);
            list.Items.Add(Activator.CreateInstance(mod.ResolveType(0x1b000004),new object[]{key,"Teste"}));
            for(int i=0;i<15;i++)options.Items.Add(i.ToString(),(mask&(1<<i))!=0);
            bool rejected=false;
            try {m.Invoke(panel,new object[]{dst,EventArgs.Empty});}
            catch(TargetInvocationException e) {
                if(!(e.InnerException is NullReferenceException))throw;
                rejected=true;
            }
            Check(rejected==refuse);
            Check(Get(dst,739)==contract && Get(dst,740)==loan);
            if(refuse) {Check(Get(work,739)!=null && Get(work,740)!=null);return;}
            Check(Get(work,739)==null && Get(work,740)==null);
            Check(Convert.ToInt32(Get(work,729))==key);
            Check(Convert.ToInt32(Get(Get(work,737),712))==((mask&16384)==0?85:72));
        }
    }
    public static void Run(byte[] image) {
        Check(IntPtr.Size==4);
        mod=Assembly.Load(image).ManifestModule;
        Trial(-1,12,0,true);Trial(0,12,0,true);Trial(42,12,0,true);
        Trial(10000,12,0,true);Trial(20000,11,0,true);
        Trial(20000,12,0,false);Trial(30000,13,32767,false);
        for(int i=0;i<15;i++)Trial(20000,12,1<<i,false);
        Console.WriteLine("RID1085_REPLICA_OK x86 22");
    }
}
