using System;
using System.Collections;
using System.Diagnostics;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Runtime.Serialization;

public static class M03Test {
    static Module m;
    static MethodInfo M(int n){return (MethodInfo)m.ResolveMethod(0x06000000+n);}
    static FieldInfo F(int n){return m.ResolveField(0x04000000+n);}
    static void Check(bool ok,string msg){if(!ok)throw new Exception("M03 "+msg);}
    static void Fail(Action a) {
        try {a();}
        catch(TargetInvocationException e) {
            if(e.InnerException is InvalidOperationException)return;
            throw;
        }
        throw new Exception("M03 false success");
    }
    static object Blank(Type t){
        var obj=FormatterServices.GetUninitializedObject(t);
        GC.SuppressFinalize(obj);
        return obj;
    }
    static object Number(FieldInfo f,int v){
        if(f.FieldType.IsEnum)return Enum.ToObject(f.FieldType,v);
        return Convert.ChangeType(v,f.FieldType);
    }
    static void Batch(Process self,IntPtr p){
        object owner=Blank(M(1394).DeclaringType);
        object writer=Activator.CreateInstance(M(1413).DeclaringType,true);
        F(1494).SetValue(writer,self);
        F(1477).SetValue(owner,writer);
        IList list=(IList)Activator.CreateInstance(F(1476).FieldType);
        F(1476).SetValue(owner,list);
        foreach(int n in new[]{2,4,8}){
            object item=Blank(F(1482).DeclaringType);
            F(1482).SetValue(item,Number(F(1482),p.ToInt32()+n));
            F(1483).SetValue(item,Number(F(1483),n));
            F(1484).SetValue(item,Convert.ChangeType(72+n,n==2?typeof(short):n==4?typeof(int):typeof(long)));
            list.Add(item);
        }
        Action run=delegate{M(1394).Invoke(owner,new object[M(1394).GetParameters().Length]);};
        Marshal.Copy(new byte[16],0,p,16);
        object mid=list[1];
        F(1482).SetValue(mid,Number(F(1482),0));
        list[1]=mid;
        Fail(run);
        Check((IntPtr)F(1495).GetValue(writer)==IntPtr.Zero,"batch close");
        Check(Marshal.ReadInt16(p,2)==74 && Marshal.ReadInt64(p,8)==0,"batch stop");
        F(1482).SetValue(mid,Number(F(1482),p.ToInt32()+4));
        list[1]=mid;
        run();
        Check(Marshal.ReadInt32(p,4)==76 && Marshal.ReadInt64(p,8)==80,"retry");
        Check((IntPtr)F(1495).GetValue(writer)==IntPtr.Zero,"batch retry close");
        Console.WriteLine("M03_BATCH stop=2 retry=3 closed=2");
    }
    static void Partial(byte[] pilot,Process self,IntPtr p){
        // Só na réplica, reduzir o pedido nativo a 1 sem mudar o contrato de 2.
        byte[] copy=(byte[])pilot.Clone();
        int i=0x2a1e0+12+9+8;
        Check(copy[i]==4 && copy[i+1]==0x8e && copy[i+2]==0x69,"length");
        copy[i]=0x17;copy[i+1]=0;copy[i+2]=0;
        m=Assembly.Load(copy).ManifestModule;
        F(667).SetValue(null,self);
        foreach(short before in new short[]{72,328}){
            Marshal.WriteInt16(p,before);
            Fail(delegate{M(604).Invoke(null,new object[]{p.ToInt32(),(short)85});});
            Check(Marshal.ReadInt16(p)==before+13,"partial");
        }
        m=Assembly.Load(pilot).ManifestModule;
        F(667).SetValue(null,self);
        Check(Convert.ToInt32(M(604).Invoke(null,new object[]{p.ToInt32(),(short)72}))==2 &&
              Marshal.ReadInt16(p)==72,"restore");
        Console.WriteLine("M03_SHORT detected=2 apparent_success=1 restored=72");
    }
    static void Matrix(byte[] pilot){
        int cases=0;
        foreach(int id in new[]{1412,1413})
        foreach(int status in new[]{0,1})
        foreach(int count in new[]{-1,0,1,2,3}){
            byte[] b=(byte[])pilot.Clone();
            int start=(id==1412?0x2a190:0x2a1e0)+12+(id==1412?11:9);
            Array.Clear(b,start,id==1412?20:18);
            b[start]=(byte)(0x16+count);b[start+1]=0xd3;b[start+2]=10;
            b[start+3]=(byte)(0x16+status);
            m=Assembly.Load(b).ManifestModule;
            object reader=Blank(M(id).DeclaringType);
            object[] args={IntPtr.Zero,new byte[2],99};
            Action invoke=delegate{M(id).Invoke(reader,args);};
            if(status!=0 && count==(id==1412?1:2)){
                invoke();Check((int)args[2]==count,"count");
            }else Fail(invoke);
            cases++;
        }
        Console.WriteLine("M03_MATRIX cases="+cases);
    }
    public static void Run(byte[] original,byte[] pilot,string[] rows){
        using(var self=Process.GetCurrentProcess()){
            IntPtr p=Marshal.AllocHGlobal(16);
            try{
                m=Assembly.Load(original).ManifestModule;
                F(667).SetValue(null,self);
                Check(Convert.ToInt32(M(604).Invoke(null,new object[]{0,(short)72}))==0,"original");
                m=Assembly.Load(pilot).ManifestModule;
                Check(M(1418).ReturnType==typeof(int) && M(1418).GetMethodBody()==null,"1418");
                F(667).SetValue(null,self);
                Check(rows.Length==6,"rows");
                for(int i=1;i<rows.Length;i++){
                    var row=rows[i].Split(',');
                    var method=M(int.Parse(row[0]));
                    var eh=method.GetMethodBody().ExceptionHandlingClauses[0];
                    Check(eh.Flags==ExceptionHandlingClauseOptions.Finally &&
                        eh.HandlerOffset==Convert.ToInt32(row[6],16),"finally");
                }
                for(int id=602;id<=605;id++){
                    int n=1<<(605-id);
                    for(int i=0;i<16;i++)Marshal.WriteByte(p,i,0xaa);
                    object v=Convert.ChangeType(72,M(id).GetParameters()[1].ParameterType);
                    Fail(delegate{M(id).Invoke(null,new object[]{0,v});});
                    object result=M(id).Invoke(null,new object[]{p.ToInt32()+1,v});
                    Check(Convert.ToInt32(result)==n,"width");
                    for(int i=0;i<16;i++)Check(Marshal.ReadByte(p,i)==(i==1?72:i>n || i==0?170:0),"guard");
                    Check(Convert.ToInt32(M(id==602?601:id==603?599:id==604?598:597).Invoke(null,new object[]{p.ToInt32()+1}))==72,"M02");
                }
                Console.WriteLine("M03_NATIVE widths=4 invalid=4 M02=4");
                Batch(self,p);
                Partial(pilot,self,p);
                Matrix(pilot);
            }finally{Marshal.FreeHGlobal(p);}
        }
    }
}
