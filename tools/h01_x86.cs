public static partial class H02Test {
    static void Init01(byte[] image,Process self){
        Load(image,self);
        M(754).Invoke(null,null);
        Check((int)F(866).GetValue(null)==0x015e9894 && (int)F(867).GetValue(null)==0x015e9858,"754");
        Set(null,745,1);
    }
    static object State01(int type,int state){
        object a=Seed(type);
        for(int i=0;i<2;i++){
            int h=b+12+i*12,v=b+64+i*16;
            int n=(state&(1<<i))==0?0:2;
            W(h+4,n==0?0:v);W(h+8,n);
            for(int j=0;j<n;j++){
                int e=b+128+i*144+j*64;
                W(v+4*j,e);
                W(e,i==0?0x129acc4:0x15caf08);
                W(e+4,i==0?0x129acb8:0x15caefc);
                W(e+16,91+j);
            }
        }
        W(b+44,0);
        return a;
    }
    static void Counts01(object a,int state){
        for(int i=0;i<2;i++){
            bool active=(state&(1<<i))!=0;
            Check(Convert.ToInt32(F(736-i).GetValue(a))==(active?2:0),"count");
            Check((bool)M(717+2*i).Invoke(a,null)==active,"getter");
        }
    }
    static byte[] Isolate01(byte[] image){
        byte[] copy=(byte[])image.Clone();
        int start=0x9ec00+12;
        int stop=start+BitConverter.ToInt32(copy,start-8)-(672-0x62);
        Check(copy[stop]==2 && copy[stop+1]==3,"747");
        Array.Clear(copy,stop,0x1ad-0x62);
        Array.Clear(copy,stop+0x25a-0x62,672-0x25a-1);
        return copy;
    }
    public static void Run01(byte[] original,byte[] pilot){
        using(var self=Process.GetCurrentProcess()){
            buf=Marshal.AllocHGlobal(2048);
            try{
                o=buf.ToInt32();b=o+1024;s=o+1536;
                Check(o>66000 && o<0x7ffff000,"buffer");
                Init01(original,self);
                int prior=0x2b540+0x62;
                byte[] control=(byte[])original.Clone();
                Array.Clear(control,prior,672-0x62-1);
                Init01(control,self);
                object a=State01(0,3);
                Set(a,735,0);Set(a,736,0);
                Invoke(a,747,false);Counts01(a,0);
                Set(null,866,0x15e9884);Set(null,867,0x15e9848);
                Invoke(a,747,false);Counts01(a,3);
                M(718).Invoke(a,new object[]{false});
                M(720).Invoke(a,new object[]{false});
                Invoke(a,749,false);
                Check(R(b+20)==0 && R(b+32)==0 && R(b+16)!=0 && R(b+28)!=0,"unsafe control");
                Console.WriteLine("H01_CONTROL missed=2 isolated_swap_counts_cleared=2");
                Init01(pilot,self);
                for(int t=0;t<2;t++){
                    for(int st=0;st<4;st++){
                        a=State01(t,st);
                        byte[] expected=Snapshot();
                        Invoke(a,749,t==1);
                        if(t==0)foreach(int off in new[]{280,288,316})expected[off]=123;
                        Same(expected);
                    }
                    for(int i=0;i<2;i++)for(int k=0;k<10;k++){
                        a=State01(t,3);
                        int h=b+12+i*12,v=R(h+4),e=R(v+4);
                        switch(k){
                            case 0:W(h+8,128);break;
                            case 1:W(h+4,0);break;
                            case 2:W(h+4,v+1);break;
                            case 3:W(v+4,0);break;
                            case 4:W(v+4,R(v));break;
                            case 5:W(e,0);break;
                            case 6:W(e+4,0);break;
                            case 7:W(h,R(h)+16);break;
                            case 8:W(v+4,b);break;
                            case 9:W(o+48,s);break;
                        }
                        var before=Snapshot();
                        Invoke(a,747,true);Invoke(a,749,true);Same(before);
                        Check((byte)F(735).GetValue(a)==1 && (byte)F(736).GetValue(a)==1,"partial");
                    }
                }
                Console.WriteLine("H01_SAVE common=4 veto_hybrid=4 invalid_calls=80");
                Init01(Isolate01(pilot),self);
                for(int t=0;t<2;t++)for(int st=0;st<4;st++){
                    a=State01(t,st);
                    byte[] before=Snapshot();
                    Invoke(a,747,false);Counts01(a,st);
                    Check((int)F(726).GetValue(a)==s,"surname");
                    foreach(int setter in new[]{718,720}){
                        M(setter).Invoke(a,new object[]{false});
                        M(setter).Invoke(a,new object[]{true});
                    }
                    Counts01(a,0);Same(before);
                    Invoke(a,747,false);Counts01(a,st);Same(before);
                    Invoke(a,749,t==1);Same(before);
                }
                Console.WriteLine("H01_LOAD states=8 reload=8 preservation=8");
            }finally{Marshal.FreeHGlobal(buf);}
        }
    }
    public static void Click01(byte[] image){
        using(var self=Process.GetCurrentProcess())
        using(var list=new System.Windows.Forms.ListBox())
        using(var options=new System.Windows.Forms.CheckedListBox()){
            Init01(image,self);
            IntPtr mem=Marshal.AllocHGlobal(8192);
            try{
                int table=mem.ToInt32();
                Check(table>66000 && table<0x7fffc000,"table");
                Set(null,745,table);
                M(751).Invoke(null,new object[]{4});
                byte[][] refs=new byte[3][];
                object panel=FormatterServices.GetUninitializedObject(M(1085).DeclaringType);
                GC.SuppressFinalize(panel);
                F(1072).SetValue(panel,list);F(1077).SetValue(panel,options);
                Set(panel,1067,1);
                for(int i=0;i<15;i++)options.Items.Add(i.ToString(),false);
                for(int i=0;i<3;i++){
                    buf=IntPtr.Add(mem,2048*(i+1));o=buf.ToInt32();b=o+1024;s=o+1536;
                    object a=State01(0,3-i);
                    W(table+4*(i+1),o);
                    W(o+280,101+i);W(o+288,201+i);W(o+316,301+i);
                    if(i==0){Set(a,734,o);F(1068).SetValue(panel,a);}
                    else list.Items.Add(Activator.CreateInstance(m.ResolveType(0x1b000004),new object[]{i+1,"D"+i}));
                    refs[i]=Snapshot();
                }
                Action run=delegate{M(1085).Invoke(panel,new object[]{null,EventArgs.Empty});};
                int last=o;
                W(last+1024+20,128);
                try{run();throw new Exception("accepted invalid batch");}
                catch(TargetInvocationException e){if(!(e.InnerException is InvalidOperationException))throw;}
                W(last+1024+20,BitConverter.ToInt32(refs[2],1024+20));
                for(int i=0;i<3;i++){buf=IntPtr.Add(mem,2048*(i+1));Same(refs[i]);}
                run();run();
                for(int i=0;i<3;i++){
                    buf=IntPtr.Add(mem,2048*(i+1));
                    foreach(int off in new[]{280,288,316})Array.Copy(refs[0],off,refs[i],off,4);
                    Same(refs[i]);
                }
                Console.WriteLine("H01_CLICK destinations=2 repeats=2 invalid_batch=1");
            }finally{Marshal.FreeHGlobal(mem);}
        }
    }
}
