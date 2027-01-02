public static partial class H02Test {
    static int[] offsets={44,48,52,80};
    static object Blank21(Type t){
        object x=FormatterServices.GetUninitializedObject(t);GC.SuppressFinalize(x);return x;
    }
    static void Init21(byte[] image,Process self){
        Load(image,self);
        M(754).Invoke(null,null);M(1171).Invoke(null,null);
        Set(null,745,1);
        foreach(int id in new[]{1233,423})RuntimeHelpers.PrepareMethod(M(id).MethodHandle);
        for(int i=0;i<4;i++){
            Check(Convert.ToInt32(F(new[]{1274,1275,1276,1273}[i]).GetValue(null))==offsets[i],"1171");
            Check(Convert.ToInt32(F(new[]{748,749,750,753}[i]).GetValue(null))==offsets[i]+236,"754");
        }
    }
    static object Person21(int t){
        object a=Seed(t);
        W(b+20,0);W(b+32,0);W(b+44,0);W(p+20,2882);
        Set(a,734,2882);
        for(int i=0;i<4;i++){
            int tag=i==3?0x15aa73c:0x150ff24;
            W(s+64*i,tag);W(s+256+64*i,tag);
            W(p+offsets[i],i==2?0:s+64*i);
            W(p+236+offsets[i],-200-i);
            Set(a,725+i,-1);
        }
        return a;
    }
    static void Edit21(object a,int i,int expected,int value){
        Check(R(p+offsets[i])==expected,"stale");
        Set(a,725+i,value);
        Invoke(a,749,false);
    }
    static void Compare21(byte[] before,int slot,int value){
        Array.Copy(BitConverter.GetBytes(value),0,before,slot-o,4);Same(before);
    }
    public static void RunP02(byte[] original,byte[] pilot){
        using(var self=Process.GetCurrentProcess()){
            buf=Marshal.AllocHGlobal(2048);
            try{
                o=buf.ToInt32();b=o+1024;s=o+1536;
                Check(o>66000 && o<0x7ffff000,"allocation");
                Init21(original,self);
                object control=Person21(1);
                for(int i=0;i<4;i++)Set(control,725+i,s+256+64*i);
                Invoke(control,749,false);
                for(int i=0;i<4;i++)Check(R(p+236+offsets[i])==s+256+64*i,"original");
                Console.WriteLine("P02_CONTROL shifted=4");
                Init21(pilot,self);
                for(int t=0;t<2;t++){
                    for(int i=0;i<4;i++){
                        object a=Person21(t);
                        int slot=p+offsets[i],old=R(slot),v=s+256+64*i;
                        var before=Snapshot();
                        Edit21(a,i,old,v);Compare21(before,slot,v);
                        Edit21(a,i,v,v);Same(before);
                        Edit21(a,i,v,old);Compare21(before,slot,old);
                    }
                    for(int k=0;k<11;k++){
                        object a=Person21(t);
                        if(k!=0)Set(a,725,s+256);
                        switch(k){
                            case 1:Set(a,726,s+320);break;
                            case 2:W(p+20,999);break;
                            case 3:W(o,0);break;
                            case 4:W(p,0);break;
                            case 5:Set(a,725,s+448);break;
                            case 6:Set(a,725,b);break;
                            case 7:W(o+48,R(p+48));break;
                            case 8:Set(a,725,s+257);break;
                            case 9:Set(a,729,t==0?p:o);break;
                            case 10:W(b+20,2);break;
                        }
                        var before=Snapshot();Invoke(a,749,true);Same(before);
                    }
                }
                object full=Person21(1);
                F(737).SetValue(full,Blank21(F(737).FieldType));
                var initial=Snapshot();
                Invoke(full,749,true);Same(initial);
                // Se o gravador for chamado na repetição, a réplica lança.
                byte[] trap=(byte[])pilot.Clone();
                int pos=0x3f49c+12;
                Check(trap[pos]==0x73,"603");
                trap[pos]=0x14;trap[pos+1]=0x7a;
                Init21(trap,self);
                object unchanged=Person21(1);
                Edit21(unchanged,1,s+64,s+64);
                // Retorno integral sem efeito deve falhar na releitura.
                trap[pos]=0x1a;trap[pos+1]=0x2a;
                Init21(trap,self);
                object fake=Person21(0);Set(fake,725,s+256);
                initial=Snapshot();Invoke(fake,749,true);Same(initial);
                Console.WriteLine("P02_GUARDS full_hybrid=blocked noop=1 fake=1");
                Console.WriteLine("P02_EDIT fields=8 repeat=8 undo=8 rejected=22");
                // Isolar leitura de identidade e quatro envios de 1233.
                byte[] copy=(byte[])pilot.Clone();
                int start=0x9ec00+12;
                int stop=start+BitConverter.ToInt32(copy,start-8)-(672-0x62);
                Array.Clear(copy,stop,0x1ad-0x62);
                Array.Clear(copy,stop+0x25a-0x62,672-0x25a-1);
                Array.Clear(copy,0x3d268+0x99,709-0x99-1);
                Init21(copy,self);
                for(int t=0;t<2;t++)for(int i=0;i<4;i++){
                    object a=Person21(t);int slot=p+offsets[i],v=s+256+64*i;
                    var before=Snapshot();
                    Edit21(a,i,R(slot),v);
                    object fresh=Blank21(M(747).DeclaringType);
                    Set(fresh,744,t);Set(fresh,729,t==0?o:p);
                    Invoke(fresh,747,false);
                    for(int j=0;j<4;j++)Check((int)F(725+j).GetValue(fresh)==R(p+offsets[j]),"reload");
                    Compare21(before,slot,v);
                    object coach=Blank21(M(1233).DeclaringType);
                    Set(coach,1378,p);
                    for(int j=0;j<4;j++)Set(coach,new[]{1391,1392,1393,1390}[j],j==i?s+64*j:R(p+offsets[j]));
                    M(1233).Invoke(coach,null);Compare21(before,slot,s+64*i);
                }
                Console.WriteLine("P02_RELOAD fresh=8 coach=8");
            }finally{Marshal.FreeHGlobal(buf);}
        }
    }
}
