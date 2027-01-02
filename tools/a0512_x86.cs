public static partial class Auditoria052 {
    static MethodInfo M512(int rid) {return (MethodInfo)mod.ResolveMethod(0x06000000+rid);}
    static void External512(int rid) {
        Reset(); Put(null,669,new int[800]);Put(null,868,32);Put(null,869,48);
        object panel=Blank(M512(rid).DeclaringType),p=Player(70000,1,85);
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
                Put(panel,541,p);Put(panel,497,combo);Put(panel,496,date);
                Put(panel,477,value);Put(panel,478,ask);
            } else {
                combo.Items.Add("A");combo.SelectedIndex=0;
                Put(panel,1211,combo);
                object club=Blank(F(1227).FieldType);
                Array teams=Array.CreateInstance(F(1027).FieldType.GetElementType(),1);
                object team=Blank(teams.GetType().GetElementType());
                Array roster=Array.CreateInstance(p.GetType(),2);
                roster.SetValue(p,0);
                Put(team,1065,roster);teams.SetValue(team,0);
                Put(club,1027,teams);Put(panel,1227,club);
            }
            Console.WriteLine("A0512 start external="+rid);
            M512(rid).Invoke(panel,rid<1000?null:new object[]{null,EventArgs.Empty});
            Console.WriteLine("A0512 external="+rid+" attempts="+Read(1272)/2);
            Check(Read(1272)==250);
        }
    }
    static void Panel512(string lang,string[] lines) {
        var strings=new System.Collections.SortedList();
        foreach(string line in lines) {
            var parts=line.Split('\t');
            if(parts[0]==lang)strings[parts[1]]=parts[2];
        }
        object dictionary=Blank(F(681).FieldType);
        Put(dictionary,683,strings);Put(null,681,dictionary);
        Reset();Put(null,1272,-1);Put(null,745,Table510);Put(null,764,28);Put(null,1293,-264);
        mod.ResolveMethod(0x060002ef).Invoke(null,new object[]{8});
        int[] bank=new int[74000];Put(null,669,bank);
        for(int k=1;k<=4;k++)Seed510(bank,k,k%2==0,100+k,86-k);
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
                opts.SetItemChecked(i,i!=14);
            }
            for(int k=2;k<=4;k++)list.Items.Add(new System.Collections.Generic.KeyValuePair<int,string>(k,"T"+k));
            var session=new Session511{panel=panel,options=opts,players=list,fault=""};
            list.SelectedIndexChanged+=session.Selected;
            button.PerformClick();
            Console.WriteLine("A0512 original="+lang+" confirmed="+session.confirmed);
            Check(session.completed && session.confirmed==3 && list.Items.Count==3);
        }
    }
    public static void Run0512(byte[] image,byte[] control,string[] lines) {
        SelectImage(control,"13ec28f9e10bd22301e26f03c1eb4f071d354ec7cf4a30281a3b3ab46dae80bf");
        foreach(int rid in new[]{20,423,1144,1145,1146})External512(rid);
        SelectImage(image,"b6361e1fe410f9ec8139d473444ae3c3594dc2a2a0a735d0063544e1f0aeb641");
        foreach(string lang in new[]{"portugues","english"})Panel512(lang,lines);
        Console.WriteLine("A0512_CLR_X86_OK");
    }
}
