using System;
using System.Reflection;
using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Runtime.Serialization;
using System.Windows.Forms;

public static class M05Test {
    static Module m;
    static IntPtr buf;
    static int o;
    static object panel,player,info;
    static DateTimePicker picker;
    static MethodInfo M(int n){return (MethodInfo)m.ResolveMethod(0x06000000+n);}
    static FieldInfo F(int n){return m.ResolveField(0x04000000+n);}
    static void Set(object a,int id,int v){
        Type t=F(id).FieldType;
        F(id).SetValue(a,t.IsEnum?Enum.ToObject(t,v):Convert.ChangeType(v,t));
    }
    static object Blank(Type t){
        object a=FormatterServices.GetUninitializedObject(t);
        GC.SuppressFinalize(a);return a;
    }
    static void Check(bool ok,string label){if(!ok)throw new Exception("M05 "+label);}
    static void W(int off,int v){Marshal.WriteInt32(buf,off,v);}
    static void Short(int off,int v){Marshal.WriteInt16(buf,off,(short)v);}
    static byte[] Snapshot(){
        byte[] d=new byte[4096];Marshal.Copy(buf,d,0,d.Length);return d;
    }
    static void Init(byte[] image,Process self){
        m=Assembly.Load(image).ManifestModule;
        foreach(int r in new[]{423,716,749,1233,604,598,599,1085})
            RuntimeHelpers.PrepareMethod(M(r).MethodHandle);
        F(667).SetValue(null,self);Set(null,745,o+3072);
        M(751).Invoke(null,new object[]{4});
        panel=Blank(M(423).DeclaringType);
        player=Blank(F(541).FieldType);info=Blank(F(737).FieldType);
        F(541).SetValue(panel,player);F(737).SetValue(player,info);
        F(496).SetValue(panel,picker);
    }
    static void Seed(int y,int month,int day){
        byte[] d=new byte[4096];new Random(52395).NextBytes(d);
        Marshal.Copy(d,0,buf,d.Length);
        int ordinal=new DateTime(y,month,day).DayOfYear-1;
        W(3076,o);W(0,0x15ab414);W(236,0x15ab12c);W(256,8825510);
        W(48,o+1024);W(284,o+2048);Short(28,72);Short(308,ordinal);Short(310,y);
        Set(panel,542,0);Set(panel,540,1);Set(player,744,0);Set(player,729,o);
        Set(player,734,8825510);Set(info,703,o);Set(info,724,0);
        Set(info,717,ordinal);Set(info,718,y);Set(info,712,72);
        picker.Value=new DateTime(y,month,day);
    }
    static void Save(bool deny,int result,int cache){
        byte[] expected=Snapshot();bool failed=false;
        try{M(423).Invoke(panel,null);}
        catch(TargetInvocationException e){
            if(!deny || !(e.InnerException is InvalidOperationException))throw;
            failed=true;
        }
        Check(deny==failed,"outcome");
        if(result!=0)Array.Copy(BitConverter.GetBytes((short)result),0,expected,310,2);
        byte[] actual=Snapshot();
        for(int i=0;i<expected.Length;i++)Check(expected[i]==actual[i],"offset "+i);
        Check((short)F(718).GetValue(info)==cache,"cache");
    }
    public static void Run(byte[] original,byte[] pilot){
        using(var self=Process.GetCurrentProcess())
        using(var date=new DateTimePicker()){
            picker=date;buf=Marshal.AllocHGlobal(4096);
            try{
                o=buf.ToInt32();Check(o>66000 && o<0x7fffe000,"allocation");
                Init(pilot,self);Seed(1983,1,31);Save(false,0,1983);
                picker.Value=new DateTime(1979,1,31);Save(false,1979,1979);
                Save(false,0,1979);
                picker.Value=new DateTime(1983,1,31);Save(false,1983,1983);
                Seed(2001,10,10);picker.Value=new DateTime(2002,10,10);
                Short(28,85);Save(false,2002,2002);
                Console.WriteLine("M05_YEAR 1983-1979-1983 preserved=4094 external_weight=85");
                for(int k=0;k<14;k++){
                    Seed(1983,1,31);picker.Value=new DateTime(1979,1,31);
                    switch(k){
                        case 0:Short(310,1981);break;
                        case 1:Short(308,31);break;
                        case 2:W(256,2882);break;
                        case 3:W(3076,o+4);break;
                        case 4:W(0,0x15ea0d4);break;
                        case 5:W(236,0);break;
                        case 6:Set(panel,540,-1);break;
                        case 7:Set(panel,540,4);break;
                        case 8:Set(panel,542,1);break;
                        case 9:Set(player,744,1);Set(player,729,o+292);break;
                        case 10:Set(info,724,1);Set(info,703,o+292);break;
                        case 11:Set(info,703,o+4);break;
                        case 12:picker.Value=new DateTime(1979,2,1);break;
                        case 13:Short(310,1979);break;
                    }
                    Save(true,0,1983);
                }
                Seed(2003,3,1);picker.Value=new DateTime(2004,3,1);Save(true,0,2003);
                Seed(2004,3,1);picker.Value=new DateTime(2003,3,2);Save(true,0,2004);
                Console.WriteLine("M05_CONFLICT veto=16");
                // Qualquer tentativa de escrita lança na réplica sem edição.
                byte[] trap=(byte[])pilot.Clone();
                int start=0x9a100+12;
                trap[start]=0x14;trap[start+1]=0x7a;
                Init(trap,self);Seed(1983,1,31);Save(false,0,1983);
                // Simular retorno integral sem escrita e confirmar a releitura.
                byte[] fake=(byte[])pilot.Clone();
                fake[start]=0x18;fake[start+1]=0x2a;
                Init(fake,self);Seed(1983,1,31);picker.Value=new DateTime(1979,1,31);
                Save(true,0,1983);
                byte[] partial=(byte[])pilot.Clone();
                int i=0x2a1e0+12+9+8;
                Check(partial[i]==4 && partial[i+1]==0x8e,"width");
                partial[i]=0x17;partial[i+1]=0;partial[i+2]=0;
                Init(partial,self);Seed(1983,1,31);picker.Value=new DateTime(1979,1,31);
                Save(true,1979,1983);Save(true,0,1983);
                Console.WriteLine("M05_FAILURE noop=1 fake=1 short=1 retry_blocked=1");
            }finally{Marshal.FreeHGlobal(buf);}
        }
    }
}
