public static partial class Auditoria052 {
    // A célula dedicada ao peso segue O+28. Todas as outras são índices
    // artificiais, distintos dos deslocamentos reais da build.
    static int Slot511(int root,int type,int field) {
        if(field==764)return root+28;
        int hybrid=0;
        if(type==1) {
            if(field==765)hybrid=1292;
            if(field==769 || field==770)hybrid=1304+field-769;
            if(field==766 || field==767)hybrid=1307-(field-766);
            if(field>=771 && field<=774)hybrid=1309+field-771;
        }
        if(hybrid!=0) {
            Check(Group59(hybrid)==Group59(field));
            return root+480+hybrid-1292;
        }
        return root+352+field-748;
    }
    sealed class Entry511 {
        public int address,width,prior,value,destination,field;
    }
    sealed class Session511 {
        public CheckedListBox options;
        public ListBox players;
        public string fault;
        public int delivered,confirmed,last;
        public bool completed;
        public object panel;
        public Func<int,int,int,int> resolve=Slot511;
        public bool blocked,mapped;
        public Action<Entry511,bool> guard;
        public int faultDestination=2;
        public readonly System.Collections.Generic.List<Entry511> journal=new System.Collections.Generic.List<Entry511>();
        int ReadValue(int address,int width) {
            int rid=width==1?597:width==2?598:599;
            return Convert.ToInt32(mod.ResolveMethod(0x06000000+rid).Invoke(null,new object[]{address}));
        }
        int Root(object p) {return Convert.ToInt32(Get(p,729));}
        int Profile(object p) {return Convert.ToInt32(Get(p,744));}
        void Validate(object p,int key) {
            int root=Root(p),type=Profile(p),person=root+(type==1?292:236);
            if((type!=0 && type!=1) || ReadValue(Table510+key*4,4)!=root ||
                ReadValue(root,4)!=(type==1?0x015ea0d4:0x015ab414) ||
                ReadValue(person,4)!=(type==1?0x015e9cdc:0x015ab12c) ||
                ReadValue(person+20,4)!=Convert.ToInt32(Get(p,734)))
                throw new InvalidOperationException("identity");
        }
        public void Selected(object sender,EventArgs args) {
            object[] batch=players.SelectedItem as object[];
            if(batch==null)return;
            int index=players.SelectedIndex;
            try {
                if(blocked)throw new InvalidOperationException("reload");
                journal.Clear();
                delivered++;
                completed=false;confirmed=0;last=0;
                if(index!=players.Items.Count-1 || batch.Length!=players.Items.Count || options.Items.Count!=15)
                    throw new InvalidOperationException("selection");
                Apply(batch);
            } catch {
                blocked=true;
                throw;
            } finally {
                players.Items.RemoveAt(index);
            }
        }
        void Apply(object[] batch) {
            int mask=0;
            for(int i=0;i<15;i++) {
                if(options.GetItemCheckState(i)==CheckState.Indeterminate)
                    throw new InvalidOperationException("ambiguous");
                if(options.GetItemChecked(i))mask|=1<<i;
            }
            int[] keys=new int[batch.Length];
            keys[0]=Convert.ToInt32(Get(panel,1067));
            for(int i=1;i<batch.Length;i++)
                keys[i]=((System.Collections.Generic.KeyValuePair<int,string>)players.Items[i-1]).Key;
            var plan=new System.Collections.Generic.List<Entry511>();
            var unique=new System.Collections.Generic.List<int>();
            for(int i=0;i<batch.Length;i++)Validate(batch[i],keys[i]);
            // Capturar o lote inteiro antes de escrever.
            for(int f=748;f<=864;f++) {
                int group=Group59(f);
                if(group<0 || (mask&(1<<group))!=0)continue;
                int width=Width59(group);
                int source=resolve(Root(batch[0]),Profile(batch[0]),f);
                for(int b=0;b<(mapped?width:1);b++) {
                    if(unique.Contains(source+b))throw new InvalidOperationException("alias");
                    unique.Add(source+b);
                }
                int value=ReadValue(source,width);
                for(int i=1;i<batch.Length;i++) {
                    int addr=resolve(Root(batch[i]),Profile(batch[i]),f);
                    for(int b=0;b<(mapped?width:1);b++) {
                        if(unique.Contains(addr+b))throw new InvalidOperationException("alias");
                        unique.Add(addr+b);
                    }
                    int prior=ReadValue(addr,width);
                    if(prior!=value)plan.Add(new Entry511{address=addr,width=width,prior=prior,
                        value=value,destination=i,field=f});
                }
            }
            plan.Sort(delegate(Entry511 a,Entry511 b) {
                return a.destination==b.destination?a.field-b.field:a.destination-b.destination;
            });
            foreach(Entry511 e in plan) {
                bool inject=e.destination==faultDestination && fault!="";
                int addr=e.address,w=e.width;
                if(inject && fault=="conflict")((int[])Get(null,669))[addr]++;
                if(inject && fault=="read")Put(null,1272,addr);
                if(inject && fault=="identity")((int[])Get(null,669))[Root(batch[2])]++;
                Validate(batch[e.destination],keys[e.destination]);
                if(resolve(Root(batch[e.destination]),Profile(batch[e.destination]),e.field)!=addr)
                    throw new InvalidOperationException("relocated");
                if(ReadValue(addr,w)!=e.prior)throw new InvalidOperationException("conflict");
                Put(null,1375,inject && fault=="false"?0:1);
                Put(null,1377,inject && fault=="short"?w-1:inject && fault=="zero"?0:
                    inject && fault=="long"?w+1:w);
                Put(null,867,inject && fault=="drift"?1:0);
                int rid=w==1?605:w==2?604:603;
                object val=Convert.ChangeType(e.value,w==1?typeof(byte):w==2?typeof(short):typeof(int));
                if(guard!=null)guard(e,false);
                journal.Add(e);
                int count=(int)mod.ResolveMethod(0x06000000+rid).Invoke(null,new object[]{addr,val});
                if(count!=w)throw new InvalidOperationException("write");
                if(inject && fault=="post")Put(null,1272,addr);
                if(ReadValue(addr,w)!=e.value)throw new InvalidOperationException("verify");
                if(guard!=null)guard(e,true);
                last=addr;confirmed++;
            }
            completed=true;
        }
    }
    // Oráculo independente da ordem dos desvios da política.
    static int Expected511(int f) {
        if(f>=803 && f<=810)return 4;
        if(f>=811 && f<=864 && f!=859)return 5;
        if(f>=778 && f<=802)return 6;
        switch(f) {
            case 748:case 749:return 0;
            case 750:return 1;
            case 753:return 2;
            case 769:case 770:return 3;
            case 766:return 7;
            case 767:return 8;
            case 771:return 9;
            case 772:return 10;
            case 773:return 11;
            case 774:return 12;
            case 765:return 13;
            case 764:return 14;
            default:return -1;
        }
    }
    static int trials511;
    static void Cycle511(int profiles,int mask,string fault,int focus) {
        Reset();
        int[] bank=new int[74000],types=new int[4];
        Put(null,669,bank);Put(null,1272,-1);
        for(int j=0;j<4;j++) {
            types[j]=(profiles>>j)&1;
            int root=Root510(j+1);
            Seed510(bank,j+1,types[j]==1,100+j,85-j);
            for(int f=748;f<=864;f++)if(f!=764)
                bank[Slot511(root,types[j],f)]=f-740+j*10;
            foreach(int r in new[]{64,68,72,76,80})bank[root+r]=root+r;
        }
        int[] before=(int[])bank.Clone(),expected=(int[])bank.Clone();
        MethodInfo click=(MethodInfo)mod.ResolveMethod(0x0600043d);
        object panel=Blank(click.DeclaringType),src=Player(Root510(1),100,85);
        object contract=Get(src,739),loan=Get(src,740),rel=Get(src,743);
        Put(panel,1067,1);Put(panel,1068,src);
        using(Button button=new Button())
        using(ListBox list=new ListBox())
        using(CheckedListBox options=new CheckedListBox()) {
            Put(panel,1072,list);Put(panel,1077,options);Put(panel,1078,button);
            for(int k=2;k<=4;k++)list.Items.Add(new System.Collections.Generic.KeyValuePair<int,string>(
                fault=="duplicate" && k==4?2:k,"D"+k));
            for(int i=0;i<(fault=="missing"?14:15);i++)options.Items.Add(i.ToString(),(mask&(1<<i))!=0);
            if(fault=="ambiguous")options.SetItemCheckState(0,CheckState.Indeterminate);
            var session=new Session511{players=list,options=options,fault=fault,
                panel=panel};
            list.SelectedIndexChanged+=session.Selected;
            button.Click+=(EventHandler)Delegate.CreateDelegate(typeof(EventHandler),panel,click);
            if(fault=="initial")Put(null,1272,Root510(4)+28);
            if(fault=="late")Put(null,1272,Slot511(Root510(4),types[3],864));
            bool failed=false;
            try {button.PerformClick();}
            catch(InvalidOperationException ex) {
                failed=true;
                if(fault=="")throw new Exception("A0511 profiles="+profiles+" mask="+mask,ex);
            }
            Check(failed==(fault!="") && session.completed==!failed);
            Check(Get(panel,1068)==src && Get(src,739)==contract && Get(src,740)==loan && Get(src,743)==rel);
            if(focus>=0) {
                int one=Slot511(Root510(2),types[1],focus),two=Slot511(Root510(3),types[2],focus);
                int value=before[Slot511(Root510(1),types[0],focus)];
                expected[one]=value;
                bool prior=fault=="read" || fault=="conflict" || fault=="identity";
                if(fault=="identity")expected[Root510(3)]++;
                if(fault=="conflict")expected[two]++;
                if(!prior)expected[two]=value+(fault=="drift"?1:0);
                Check(session.confirmed==1 && session.last==one && Read(870)==(prior?1:2));
            } else if(failed) {
                Check(Read(870)==0 && session.confirmed==0);
            } else {
                int[] sizes={2,1,1,2,8,53,25,1,1,1,1,1,1,1,1};
                int count=0;
                for(int g=0;g<15;g++)if((mask&(1<<g))==0)count+=3*sizes[g];
                Check(session.delivered==1 && Read(870)==count && session.confirmed==count);
                for(int f=748;f<=864;f++) {
                    int g=Expected511(f);
                    if(g<0 || (mask&(1<<g))!=0)continue;
                    for(int j=1;j<=3;j++)
                        expected[Slot511(Root510(j+1),types[j],f)]=before[Slot511(Root510(1),types[0],f)];
                }
                Check(list.Items.Count==3);
                button.PerformClick();
                Check(session.completed && session.delivered==2 && session.confirmed==0 && Read(870)==count);
            }
            Check(list.Items.Count==3 && options.Items.Count==(fault=="missing"?14:15));
            for(int i=0;i<bank.Length;i++)if(expected[i]!=bank[i])
                throw new Exception("A0511 unexpected cell "+i+" fault="+fault);
            trials511++;
        }
    }
    public static void Run0511(byte[] image) {
        SelectImage(image,"b6361e1fe410f9ec8139d473444ae3c3594dc2a2a0a735d0063544e1f0aeb641");
        mod.ResolveMethod(0x060002ef).Invoke(null,new object[]{8});
        Put(null,745,Table510);Put(null,764,28);Put(null,1293,-264);
        trials511=0;
        for(int p=0;p<16;p++)Cycle511(p,0,"",-1);
        foreach(int p in new[]{5,10}) {
            foreach(int m in new[]{32767,10922,21845})Cycle511(p,m,"",-1);
            for(int i=0;i<15;i++) {
                Cycle511(p,1<<i,"",-1);
                Cycle511(p,32767^(1<<i),"",-1);
            }
            foreach(string fault in new[]{"initial","late","duplicate","missing","ambiguous"})
                Cycle511(p,0,fault,-1);
            foreach(int f in new[]{771,764,766})
                foreach(string fault in new[]{"read","conflict","identity","false","zero","short","long","drift","post"})
                    Cycle511(p,32767^(1<<Group59(f)),fault,f);
        }
        Check(trials511==146);
        Console.WriteLine("A0511_CLR_X86_OK trials="+trials511+" repeated=82 profiles=16 faults=64");
    }
}
