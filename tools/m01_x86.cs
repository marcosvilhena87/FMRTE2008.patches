using System;
using System.Diagnostics;
using System.Reflection;
using System.Runtime.InteropServices;

public static class M01Test {
    [DllImport("kernel32.dll")]
    static extern bool GetHandleInformation(IntPtr h,out uint flags);
    static Module m;
    static MethodInfo Method(int id) {return (MethodInfo)m.ResolveMethod(0x06000000+id);}
    static FieldInfo Field(int id) {return m.ResolveField(0x04000000+id);}
    static void Assert(bool ok,string what) {if(!ok)throw new Exception("M01 "+what);}
    static IntPtr Handle(object o) {return (IntPtr)Field(1495).GetValue(o);}
    static void Reject(Action action,Type error) {
        try {action();}
        catch(TargetInvocationException e) {
            if(e.InnerException.GetType()==error)return;
            throw;
        }
        throw new Exception("M01 accepted");
    }
    static void Audit(string[] rows) {
        int total=0,finallyCount=0;
        for(int i=1;i<rows.Length;i++) {
            string[] row=rows[i].Split(',');
            int id=int.Parse(row[0]),close=Convert.ToInt32(row[4],16);
            var body=Method(id).GetMethodBody();
            foreach(ExceptionHandlingClause clause in body.ExceptionHandlingClauses) {
                if(clause.Flags!=ExceptionHandlingClauseOptions.Finally)continue;
                finallyCount++;
                Assert(close<clause.HandlerOffset || close>=clause.HandlerOffset+clause.HandlerLength,"finally");
            }
            total++;
        }
        Assert(total==21 && finallyCount==4,"routes");
        Console.WriteLine("M01 callers="+total+" finally="+finallyCount+" close_in_finally=0");
    }
    static void Denied(string[] rows,Process idle,object reader) {
        Field(667).SetValue(null,idle);
        Field(1494).SetValue(reader,idle);
        int failed=0;
        for(int i=1;i<rows.Length;i++) {
            string[] row=rows[i].Split(',');
            int id=int.Parse(row[0]);
            MethodInfo method=Method(id);
            object instance=null;
            if(!method.IsStatic) {
                instance=System.Runtime.Serialization.FormatterServices.GetUninitializedObject(method.DeclaringType);
                GC.SuppressFinalize(instance);
            }
            if(row[1]!="local")Field(int.Parse(row[1].Substring(6))).SetValue(instance,reader);
            object[] args=new object[method.GetParameters().Length];
            if(id>=1344 && id<=1374) {
                if(id==1344 || id==1372)args[0]=(short)1;
                else if(id==1347 || id==1348 || id==1374)args[0]=(long)1;
                else args[0]=1;
            }
            try {method.Invoke(instance,args);}
            catch(TargetInvocationException e) {
                if(!(e.InnerException is InvalidOperationException) ||
                   !e.InnerException.StackTrace.Contains("OpenProcess"))throw;
                Assert(Handle(reader)==IntPtr.Zero,"retained");
                failed++;
                continue;
            }
            throw new Exception("M01 reached consumer "+id);
        }
        Assert(failed==21,"denied consumers");
        Console.WriteLine("M01_DENIED callers="+failed);
    }
    public static void Run(byte[] original,byte[] pilot,string[] rows) {
        Assert(IntPtr.Size==4,"x86");
        using(var self=Process.GetCurrentProcess())
        using(var idle=Process.GetProcessById(0)) {
            foreach(bool patch in new[]{false,true}) {
                m=Assembly.Load(patch?pilot:original).ManifestModule;
                Audit(rows);
                var open=Method(1409);
                var close=Method(1410);
                var api=Method(1415);
                Assert((api.Attributes & MethodAttributes.PinvokeImpl)!=0 && api.GetMethodBody()==null,"pinvoke");
                var reader=Activator.CreateInstance(open.DeclaringType,true);
                Action start=delegate{open.Invoke(reader,null);};
                Action stop=delegate{close.Invoke(reader,null);};
                Field(1494).SetValue(reader,idle);
                if(patch)Reject(start,typeof(InvalidOperationException));else start();
                Assert(Handle(reader)==IntPtr.Zero,"denied");
                if(patch) {
                    stop();
                    Denied(rows,idle,reader);
                    Field(1495).SetValue(reader,new IntPtr(-1));
                    Reject(start,typeof(InvalidOperationException));
                    Reject(stop,typeof(Exception));
                    Field(1495).SetValue(reader,IntPtr.Zero);
                }
                Field(1494).SetValue(reader,self);
                uint flags;
                for(int i=0;i<32;i++) {
                    start();
                    IntPtr h=Handle(reader);
                    Assert(h!=IntPtr.Zero && GetHandleInformation(h,out flags),"opened");
                    try {
                        if(patch) {
                            Reject(start,typeof(InvalidOperationException));
                            Assert(h==Handle(reader),"lost handle");
                        }
                        if(i==1)throw new OperationCanceledException();
                    } catch(OperationCanceledException) {Assert(i==1,"unexpected");}
                    finally {stop();}
                    Assert(!GetHandleInformation(h,out flags),"closed");
                    Assert(Handle(reader)==(patch?IntPtr.Zero:h),"stored");
                    if(patch)stop();
                }
                var ptr=Marshal.AllocHGlobal(2);
                try {
                    Marshal.WriteInt16(ptr,72);
                    Field(667).SetValue(null,self);
                    Assert((short)Method(598).Invoke(null,new object[]{ptr.ToInt32()})==72,"598");
                    if(patch) {
                        Field(667).SetValue(null,idle);
                        Reject(delegate{Method(598).Invoke(null,new object[]{ptr.ToInt32()});},
                               typeof(InvalidOperationException));
                        Field(667).SetValue(null,self);
                        Assert((short)Method(598).Invoke(null,new object[]{ptr.ToInt32()})==72,"retry");
                    }
                } finally {Marshal.FreeHGlobal(ptr);}
                Console.WriteLine("M01_OK patch="+patch+" cycles=32 denied=1 self_read=72");
            }
        }
    }
}
