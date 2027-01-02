using System;
using System.Reflection;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Runtime.CompilerServices;

public static class M02Test {
    static Module m;
    static MethodInfo M(int n){return (MethodInfo)m.ResolveMethod(0x06000000+n);}
    static FieldInfo F(int n){return m.ResolveField(0x04000000+n);}
    static void Check(bool ok,string msg){if(!ok)throw new Exception("M02 "+msg);}
    static void Fail(Action a,Type error) {
        try {a();}
        catch(TargetInvocationException e) {
            if(e.InnerException.GetType()==error)return;
            throw;
        }
        throw new Exception("M02 failure accepted");
    }
    static object Reader(Process self) {
        object r=Activator.CreateInstance(M(1411).DeclaringType,true);
        F(1494).SetValue(r,self);
        return r;
    }
    static void Validate(byte[] image,string[] rows,Process self) {
        m=Assembly.Load(image).ManifestModule;
        Check(M(1417).GetMethodBody()==null && M(1417).ReturnType==typeof(bool),"1417");
        for(int i=1;i<rows.Length;i++){
            var row=rows[i].Split(',');
            var method=M(int.Parse(row[0]));
            RuntimeHelpers.PrepareMethod(method.MethodHandle);
            int start=Convert.ToInt32(row[6],16);
            var body=method.GetMethodBody();
            bool found=false;
            foreach(ExceptionHandlingClause eh in body.ExceptionHandlingClauses) {
                if(eh.HandlerOffset!=start || eh.Flags!=ExceptionHandlingClauseOptions.Finally)continue;
                Check(eh.TryOffset==Convert.ToInt32(row[2],16)+5,"open");
                foreach(string read in row[3].Split(' ')){
                    int site=Convert.ToInt32(read.Split('/')[1],16);
                    Check(site>=eh.TryOffset && site<eh.TryOffset+eh.TryLength,"read");
                }
                byte[] code=body.GetILAsByteArray();
                int end=start+eh.HandlerLength;
                Check(code[end-1]==0xdc && code[end-6]==0x6f &&
                      BitConverter.ToInt32(code,end-5)==0x06000582,"finally");
                found=true;
            }
            Check(found,"missing finally");
        }
        Check(rows.Length==17,"readers");
        Console.WriteLine("M02_JIT consumers=16 protected=22");
        F(667).SetValue(null,self);
        IntPtr buf=Marshal.AllocHGlobal(64);
        try {
            Marshal.Copy(new byte[64],0,buf,64);
            foreach(int id in new[]{597,598,599,601}) {
                object[] args={buf.ToInt32()};
                Check(Convert.ToInt64(M(id).Invoke(null,args))==0,"zero");
                args[0]=0;
                Fail(delegate{M(id).Invoke(null,args);},typeof(InvalidOperationException));
            }
            Marshal.WriteInt16(buf,72);
            Check((short)M(598).Invoke(null,new object[]{buf.ToInt32()})==72,"72");
            foreach(int id in new[]{594,595,596,600}) {
                var method=M(id);
                var pars=method.GetParameters();
                object[] args=new object[pars.Length];
                for(int j=0;j<args.Length;j++) {
                    Type t=pars[j].ParameterType;
                    if(t==typeof(string))args[j]="ab";
                    else if(t.IsPrimitive)args[j]=Convert.ChangeType(j==0?0:2,t);
                }
                Fail(delegate{method.Invoke(null,args);},typeof(InvalidOperationException));
            }
            Console.WriteLine("M02_READ zero=4 invalid=8 retry=72");
        } finally {Marshal.FreeHGlobal(buf);}
    }
    static void Inject(byte[] image,string[] rows,Process self) {
        byte[] copy=(byte[])image.Clone();
        for(int i=1;i<rows.Length;i++){
            var r=rows[i].Split(',');
            int id=int.Parse(r[0]);
            if(id<1000)continue;
            int p=Convert.ToInt32(r[7],16)-0x1e00+12+Convert.ToInt32(r[2],16)+5;
            Array.Clear(copy,p,id==1344?6:id>=1372?3:5);
            copy[p]=0x14;copy[p+1]=0x7a;
        }
        m=Assembly.Load(copy).ManifestModule;
        foreach(int id in new[]{1344,1345,1346,1347,1348,1372,1373,1374}) {
            object reader=Reader(self);
            object owner=System.Runtime.Serialization.FormatterServices.GetUninitializedObject(M(id).DeclaringType);
            GC.SuppressFinalize(owner);
            F(id>=1372?1470:1460).SetValue(owner,reader);
            object arg=1;
            if(id==1344 || id==1372)arg=(short)1;
            if(id==1347 || id==1348 || id==1374)arg=(long)1;
            Fail(delegate{M(id).Invoke(owner,new object[]{arg});},typeof(NullReferenceException));
            Check((IntPtr)F(1495).GetValue(reader)==IntPtr.Zero,"leak");
        }
        Console.WriteLine("M02_INTERRUPTED closed=8");
    }
    public static void Run(byte[] original,byte[] pilot,string[] rows) {
        using(var self=Process.GetCurrentProcess()) {
            m=Assembly.Load(original).ManifestModule;
            F(667).SetValue(null,self);
            Check((short)M(598).Invoke(null,new object[]{0})==0,"control");
            Validate(pilot,rows,self);
            Inject(pilot,rows,self);
            foreach(int status in new[]{0,1})foreach(int count in new[]{0,1,2,3}) {
                // Simular indicador e contagem somente em cópia privada.
                byte[] copy=(byte[])pilot.Clone();
                int p=0x3f980+12+11;
                Array.Clear(copy,p,16);
                copy[p]=(byte)(0x16+count);copy[p+1]=0x0b;copy[p+2]=(byte)(0x16+status);
                m=Assembly.Load(copy).ManifestModule;
                object r=Reader(self);
                object[] args={IntPtr.Zero,(uint)2,0};
                if(status==1 && count==2) {
                    byte[] v=(byte[])M(1411).Invoke(r,args);
                    Check(v.Length==2 && v[0]==0 && (int)args[2]==2,"full");
                } else Fail(delegate{M(1411).Invoke(r,args);},typeof(InvalidOperationException));
            }
            Console.WriteLine("M02_NATIVE_MATRIX_OK cases=8");
        }
    }
}
