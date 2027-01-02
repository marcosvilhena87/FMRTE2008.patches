public static partial class Auditoria052 {
    // Adaptador de teste exclusivo. Nunca encaminhar um grupo diferente do peso.
    static int OnlyWeight5132(int root,int type,int field) {
        if(field!=764 || (type!=0 && type!=1))throw new InvalidOperationException("scope");
        int address=Address512(root,type,field);
        if(address!=checked(root+28))throw new InvalidOperationException("offset");
        return address;
    }
    static void Weight5132(Button button,Session511 session,int[] bank,int[] initial,string lang) {
        session.resolve=OnlyWeight5132;
        int target=Root510(2)+28;
        Check(Read(764)==28 && Read(1293)==-264 && initial[target]==72);
        button.PerformClick();
        Check(session.completed && session.confirmed==1 && session.journal.Count==1 && Read(870)==1);
        var e=session.journal[0];
        Check(e.field==764 && e.destination==1 && e.address==target && e.width==2);
        Check(e.prior==72 && e.value==85);
        for(int i=0;i<bank.Length;i++)Check(bank[i]==(i==target?85:initial[i]));
        Check(Reconcile512(bank,initial,session));
        for(int k=1;k<=2;k++) {
            int count=0;
            for(int f=748;f<=864;f++)if(Expected511(f)>=0 && f!=764) {
                int a=Address512(Root510(k),k-1,f);
                Check(bank[a]==initial[a]);
                try {OnlyWeight5132(Root510(k),k-1,f);throw new Exception("scope");}
                catch(InvalidOperationException) {count++;}
            }
            Check(count==99);
        }
        session.options.SetItemChecked(6,false);
        try {button.PerformClick();throw new Exception("mask");}
        catch(InvalidOperationException) {Check(session.blocked && Read(870)==1);}
        for(int i=0;i<bank.Length;i++)Check(bank[i]==initial[i]);
        Console.WriteLine("A05132_WEIGHT_OK lang="+lang+" writes=1 restored=1 rejected=198");
    }
}
