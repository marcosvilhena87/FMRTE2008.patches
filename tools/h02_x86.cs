using System;
using System.Reflection;
using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Runtime.Serialization;

public static class H02Test {
    static Module m;
    static IntPtr buf;
    static int o,b,s,p;
    static MethodInfo M(int n){return (MethodInfo)m.ResolveMethod(0x06000000+n);}
    static FieldInfo F(int n){return m.ResolveField(0x04000000+n);}
    static void Set(object a,int id,int v){F(id).SetValue(a,Convert.ChangeType(v,F(id).FieldType));}
    static void Check(bool ok,string w){if(!ok)throw new Exception("H02 "+w);}
    static void W(int a,int v){Marshal.WriteInt32(new IntPtr(a),v);}
    static int R(int a){return Marshal.ReadInt32(new IntPtr(a));}
    static byte[] Snapshot(){byte[] d=new byte[2048];Marshal.Copy(buf,d,0,d.Length);return d;}
    static void Same(byte[] d){
        byte[] now=Snapshot();
        for(int i=0;i<now.Length;i++)Check(d[i]==now[i],"changed "+i);
    }
    static object Seed(int type){
        Marshal.Copy(new byte[2048],0,buf,2048);
        p=o+(type==0?236:292);
        W(o,type==0?0x015ab414:0x015ea0d4);
        W(p,type==0?0x015ab12c:0x015e9cdc);
        W(o+48,b);W(p+48,s);
        W(b+12,0x015e9848);W(b+24,0x015e9884);W(b+36,0x015e98fc);
        W(b+20,2);W(b+32,3);W(b+44,4);
        W(s+12,0x015e9858);W(s+24,0x015e9894);
        W(s+20,7);W(s+32,8);
        object a=FormatterServices.GetUninitializedObject(M(747).DeclaringType);
        GC.SuppressFinalize(a);
        Set(a,744,type);Set(a,729,type==0?o:p);
        Set(a,735,1);Set(a,736,1);
        for(int i=725;i<=728;i++)Set(a,i,123);
        return a;
    }
    static void Load(byte[] image,Process self){
        m=Assembly.Load(image).ManifestModule;
        foreach(int r in new[]{747,749,1085,1409,1410,1411,1412,1413})
            RuntimeHelpers.PrepareMethod(M(r).MethodHandle);
        F(667).SetValue(null,self);
        Set(null,865,48);Set(null,868,32);Set(null,869,20);
        Set(null,866,0x015e9894);Set(null,867,0x015e9858);
        Set(null,745,1);Set(null,747,256);Set(null,1275,48);
        Set(null,1279,20);Set(null,1274,44);Set(null,1276,52);Set(null,1273,80);
        Set(null,748,280);Set(null,749,284);Set(null,750,288);Set(null,753,316);
    }
    static void Invoke(object a,int r,bool deny){
        try{M(r).Invoke(a,r==747?new object[]{F(729).GetValue(a),true}:null);}
        catch(TargetInvocationException e){
            if(deny && e.InnerException is InvalidOperationException)return;
            throw;
        }
        Check(!deny,"accepted "+r);
    }
    public static void Run(byte[] original,byte[] pilot){
        using(var self=Process.GetCurrentProcess()){
            buf=Marshal.AllocHGlobal(2048);
            try{
                o=buf.ToInt32();b=o+1024;s=o+1536;
                Check(o>66000 && o<0x7ffff000,"allocation");
                Load(original,self);
                object a=Seed(1);
                Invoke(a,749,false);
                Check(R(s+20)==1 && R(s+32)==1,"control");
                Console.WriteLine("H02_ORIGINAL synthetic surname writes=2");
                Load(pilot,self);
                for(int t=0;t<2;t++){
                    for(int k=0;k<13;k++){
                        a=Seed(t);
                        switch(k){
                            case 0:W(o,0);break;
                            case 1:W(p,0);break;
                            case 2:W(o+48,0);break;
                            case 3:W(o+48,s);break;
                            case 4:W(o+48,b+1);break;
                            case 5:W(b+12,0x015e9858);break;
                            case 6:W(b+24,0x015e9894);break;
                            case 7:W(b+36,0);break;
                            case 8:W(p+48,b+20);break;
                            case 9:W(o+48,p);break;
                            case 10:Set(a,744,2);break;
                            case 11:Set(a,729,t==0?p:o);break;
                            case 12:Set(a,729,0);break;
                        }
                        byte[] before=Snapshot();
                        Invoke(a,747,true);Invoke(a,749,true);Same(before);
                    }
                    a=Seed(t);
                    var expected=Snapshot();
                    Invoke(a,749,t==1);
                    if(t==0)foreach(int off in new[]{280,288,316})expected[off]=123;
                    Same(expected);
                }
                Console.WriteLine("H02_GUARDS rejected=52 common=protected hybrid=blocked");
                // Isolar clínica e identidade, sem entidades aninhadas ou leitura de texto.
                byte[] fixture=(byte[])pilot.Clone();
                int start=0x9ec00+12;
                int len=BitConverter.ToInt32(fixture,start-8);
                int stop=start+len-(672-0x62);
                Check(fixture[stop]==2 && fixture[stop+1]==3,"boundary");
                Array.Clear(fixture,stop,0x1ad-0x62);
                Array.Clear(fixture,stop+0x25a-0x62,672-0x25a-1);
                Load(fixture,self);
                for(int t=0;t<2;t++){
                    a=Seed(t);
                    int address=(int)F(729).GetValue(a);
                    var before=Snapshot();
                    Invoke(a,747,false);
                    Check((int)F(729).GetValue(a)==address,"identity");
                    Check((int)F(726).GetValue(a)==s,"surname");
                    Set(null,868,33);Invoke(a,747,true);Set(null,868,32);
                    Set(null,748,284);Invoke(a,749,true);Set(null,748,280);
                    Same(before);
                }
                Console.WriteLine("H02_LOAD surname=2 offsets_rejected=4");
            }finally{Marshal.FreeHGlobal(buf);}
        }
    }
}
