public static partial class Auditoria052 {
    static MethodInfo M512(int rid) {return (MethodInfo)mod.ResolveMethod(0x06000000+rid);}
    static void External512(int rid) {
        Reset(); Put(null,669,new int[800]);Put(null,868,32);Put(null,869,48);
        object panel=Blank(M512(rid).DeclaringType),p=Player(70000,1,85);
        object last=Player(71000,2,72);
        foreach(object player in new[]{p,last}) {
            Put(player,735,1);Put(player,736,1);Put(Get(player,737),704,25);
        }
        Put(p,740,null);
        Put(Get(p,739),366,72000);
        using(var combo=new ComboBox())
        using(var moves=new CheckedListBox())
        using(var date=new DateTimePicker())
        using(var value=new TextBox())
        using(var ask=new TextBox()) {
            if(rid==20) {
                for(int i=0;i<48;i++)moves.Items.Add(i.ToString(),i==1);
                Put(panel,3,moves);Put(panel,18,p);
            } else if(rid==423) {
                date.Value=new DateTime(1991,4,2);
                Put(panel,541,p);Put(panel,497,combo);Put(panel,496,date);
                Put(panel,477,value);Put(panel,478,ask);
            } else {
                combo.Items.Add("A");combo.SelectedIndex=0;
                Put(panel,1211,combo);
                object club=Blank(F(1227).FieldType);
                Array teams=Array.CreateInstance(F(1027).FieldType.GetElementType(),1);
                object team=Blank(teams.GetType().GetElementType());
                Array roster=Array.CreateInstance(p.GetType(),2);
                roster.SetValue(p,0);roster.SetValue(last,1);
                Put(team,1065,roster);teams.SetValue(team,0);
                Put(club,1027,teams);Put(panel,1227,club);
            }
            Console.WriteLine("A0512 start external="+rid);
            M512(rid).Invoke(panel,rid<1000?null:new object[]{null,EventArgs.Empty});
            Console.WriteLine("A0512 external="+rid+" attempts="+Read(1272)/2);
            Check(Read(1272)==250);
            if(rid==20)Check(Convert.ToInt64(Get(Get(p,737),723))!=0);
            if(rid==423)Check(Convert.ToInt32(Get(Get(p,737),718))==1991);
            if(rid>=1144) {
                int field=rid==1144?736:rid==1145?735:704;
                int first=Convert.ToInt32(Get(rid==1146?Get(p,737):p,field));
                int final=Convert.ToInt32(Get(rid==1146?Get(last,737):last,field));
                Console.WriteLine("A0512 roster="+rid+" first="+first+" last="+final);
                Check(first==(rid==1146?10000:0) && final==(rid==1146?25:1));
            }
        }
    }
    static readonly int[] Hybrid512=new int[865];
    static int Address512(int root,int type,int field) {
        int off=Read(type==1?Hybrid512[field]:field);
        int group=Expected511(field);
        if(group>=4 && group<=6) {
            int slot=group==4?(type==1?292+Read(1291):Read(752)):(type==1?292+Read(776):Read(777));
            int ptr=(int)M512(599).Invoke(null,new object[]{root+slot});
            if(ptr<75000 || ptr>79900)throw new InvalidOperationException("indirect");
            return checked(ptr+off);
        }
        return checked(root+292*type+off);
    }
    static void VerifyMap512(string[] rows) {
        M512(754).Invoke(null,null);M512(1171).Invoke(null,null);
        Check(rows.Length==101 && Read(752)==440 && Read(1291)==204 && Read(777)==204 && Read(776)==-88);
        for(int i=1;i<rows.Length;i++) {
            string[] a=rows[i].Split(',');
            int f=int.Parse(a[1]),h=int.Parse(a[7]),g=int.Parse(a[0]);
            Check(Expected511(f)==g && Width59(g)==int.Parse(a[3]) && F(f).Name==a[2]);
            Check(Read(f)==int.Parse(a[5]) && Read(h)+(f==h?0:292)==int.Parse(a[6]));
            Check(Hybrid512[f]==0);Hybrid512[f]=h;
        }
    }
    static bool Reconcile512(int[] bank,int[] initial,Session511 session) {
        // Somente banco privado. Recusar toda a recuperação se o estado divergir.
        int[] predicted=(int[])initial.Clone();
        foreach(var e in session.journal) {
            if(initial[e.address]!=e.prior)return false;
            predicted[e.address]=e.value;
        }
        for(int i=0;i<bank.Length;i++)if(bank[i]!=predicted[i])return false;
        foreach(var e in session.journal)bank[e.address]=e.prior;
        for(int i=0;i<bank.Length;i++)Check(bank[i]==initial[i]);
        return true;
    }
    static void Panel512(string lang,string[] lines,bool partial,bool weight=false,string audit=null) {
        var strings=new System.Collections.SortedList();
        foreach(string line in lines) {
            var parts=line.Split('\t');
            if(parts[0]==lang)strings[parts[1]]=parts[2];
        }
        object dictionary=Blank(F(681).FieldType);
        Put(dictionary,683,strings);Put(null,681,dictionary);
        Reset();Put(null,1272,-1);Put(null,745,Table510);Put(null,764,28);Put(null,1293,-264);
        mod.ResolveMethod(0x060002ef).Invoke(null,new object[]{8});
        int[] bank=new int[81000];Put(null,669,bank);
        for(int k=1;k<=4;k++) {
            int root=Root510(k),type=(k+1)%2;
            Seed510(bank,k,type==1,100+k,86-k);
            bank[root+204]=75000+k*256;
            bank[root+(type==1?496:440)]=77000+k*256;
            for(int f=748;f<=864;f++)if(Expected511(f)>=0 && f!=764)
                bank[Address512(root,type,f)]=f-740+10*k;
        }
        if(weight) {
            Seed510(bank,1,false,2111614,85);
            Seed510(bank,2,true,2882,72);
            int root=Root510(2);
            bank[bank[root+204]+48]=11;
            bank[bank[root+204]+49]=3;
        }
        int[] initial=(int[])bank.Clone();
        Console.WriteLine("A0512 ctor="+lang);
        using(var panel=(UserControl)Activator.CreateInstance(M512(1085).DeclaringType,true)) {
            M512(1080).Invoke(panel,new object[]{panel,EventArgs.Empty});
            M512(1083).Invoke(panel,new object[]{1});
            var opts=(CheckedListBox)Get(panel,1077);
            var list=(ListBox)Get(panel,1072);
            var button=(Button)Get(panel,1078);
            Check(opts.Items.Count==15);
            for(int i=0;i<15;i++) {
                Check((string)opts.Items[i]==(string)strings[(i<6?5005+i:5011+i).ToString()]);
                opts.SetItemChecked(i,weight && i<14);
            }
            for(int k=2;k<=(weight?2:4);k++)list.Items.Add(new System.Collections.Generic.KeyValuePair<int,string>(k,"T"+k));
            var session=new Session511{panel=panel,options=opts,players=list,fault=partial?"false":"",mapped=true,resolve=Address512};
            list.SelectedIndexChanged+=session.Selected;
            if(weight) {
                if(audit!=null) {Audit5133(button,session,bank,initial,audit);return;}
                Weight5132(button,session,bank,initial,lang);
                return;
            }
            try {button.PerformClick();Check(!partial);}
            catch(InvalidOperationException) {if(!partial)throw;}
            Check(list.Items.Count==3);
            if(partial) {
                Check(session.blocked && session.confirmed==100 && session.journal.Count==101 && Read(870)==101);
                try {button.PerformClick();throw new Exception("retry");}
                catch(InvalidOperationException) {Check(Read(870)==101);}
                int last=session.journal[100].address;
                int[] conflict=(int[])bank.Clone();conflict[last]++;
                Check(!Reconcile512(conflict,initial,session) && conflict[last]==bank[last]+1);
                Check(Reconcile512(bank,initial,session));
            } else {
                Check(session.completed && session.confirmed==300 && Read(870)==300);
                int[] expected=(int[])initial.Clone();
                for(int f=748;f<=864;f++)if(Expected511(f)>=0)
                    for(int k=2;k<=4;k++)expected[Address512(Root510(k),(k+1)%2,f)]=initial[Address512(Root510(1),0,f)];
                for(int i=0;i<bank.Length;i++)Check(bank[i]==expected[i]);
                for(int i=0;i<15;i++)opts.SetItemChecked(i,true);
                bank[Root510(2)+28]=73;
                button.PerformClick();Check(session.completed && session.confirmed==0 && Read(870)==300);
                Check(bank[Root510(2)+28]==73);
            }
            Console.WriteLine("A0512 original="+lang+" partial="+partial+" attempts="+Read(870));
        }
    }
    public static void Run0512(byte[] image,byte[] control,string[] lines,string[] rows) {
        SelectImage(control,"13ec28f9e10bd22301e26f03c1eb4f071d354ec7cf4a30281a3b3ab46dae80bf");
        foreach(int rid in new[]{20,423,1144,1145,1146})External512(rid);
        SelectImage(image,"b6361e1fe410f9ec8139d473444ae3c3594dc2a2a0a735d0063544e1f0aeb641");
        VerifyMap512(rows);
        foreach(string lang in new[]{"portugues","english"}) {
            Panel512(lang,lines,false);Panel512(lang,lines,true);
            Panel512(lang,lines,false,true);
            foreach(string test in Cases5133)Panel512(lang,lines,false,true,test);
            Console.WriteLine("A05133_OK lang="+lang+" cases="+Cases5133.Length);
        }
        Console.WriteLine("A0512_CLR_X86_OK");
    }
}
