public static partial class Auditoria052 {
    static readonly string[] Cases5133={"ok","source","sourceID","targetID","target","hab","clinic",
        "short","zero","long","false","post","drift","lateSource","lateMAC"};
    static void Audit5133(Button button,Session511 s,int[] bank,int[] initial,string test) {
        int src=Root510(1),dst=Root510(2),target=dst+28;
        int changed=test=="source"||test=="lateSource"?src+28:
            test=="sourceID"?src+256:test=="targetID"?dst+312:test=="target"?target:
            test=="hab"?dst+204:test=="clinic"?dst+48:test=="lateMAC"?bank[dst+204]+48:-1;
        bool late=test.StartsWith("late"),early=changed>=0 && !late;
        s.resolve=OnlyWeight5132;
        s.faultDestination=1;
        s.fault=test=="ok" || changed>=0?"":test;
        int guards=0;
        s.guard=delegate(Entry511 e,bool after) {
            guards++;
            if(changed>=0 && after==late)bank[changed]++;
            if(e.field!=764 || e.width!=2 || e.destination!=1 || e.address!=target ||
               e.prior!=initial[target] || e.value!=initial[src+28])
                throw new InvalidOperationException("plan");
            for(int i=0;i<bank.Length;i++)
                if(bank[i]!=(after && i==target?e.value:initial[i]))
                    throw new InvalidOperationException("snapshot");
        };
        bool failed=false,recovered=false;
        try {button.PerformClick();}
        catch(InvalidOperationException) {
            failed=true;
            if(s.journal.Count==1)recovered=Reconcile512(bank,initial,s);
        }
        Check(failed==(test!="ok") && s.blocked==failed && s.completed==!failed);
        Check(guards==(late || !failed?2:1) && Read(870)==(early?0:1));
        Check(recovered==(failed && !early && !late && test!="drift"));
        for(int i=0;i<bank.Length;i++) {
            int expected=initial[i];
            if(i==changed)expected++;
            if(i==target && !early && !recovered)expected=test=="drift"?86:85;
            Check(bank[i]==expected);
        }
        if(failed) {
            try {button.PerformClick();throw new Exception("retry");}
            catch(InvalidOperationException) {Check(Read(870)==(early?0:1));}
        }
    }
}
