public static partial class Auditoria052 {
    // Endereços exclusivos da bancada. O RID do deslocamento identifica o campo.
    static int Group59(int r) {
        if(r==748 || r==749)return 0;
        if(r==750)return 1;
        if(r==753)return 2;
        if(r==769 || r==770 || r==1304 || r==1305)return 3;
        if(r>=803 && r<=810)return 4;
        if(r>=811 && r<=864 && r!=859)return 5;
        if(r>=778 && r<=802)return 6;
        if(r==766 || r==1307)return 7;
        if(r==767 || r==1306)return 8;
        if(r>=771 && r<=774)return 9+r-771;
        if(r>=1309 && r<=1312)return 9+r-1309;
        if(r==765 || r==1292)return 13;
        if(r==764 || r==1293)return 14;
        return -1;
    }
    static int Width59(int g) {
        return g<=2 || g==7 || g==8 ? 4 : g==3 || g>=13 ? 2 : 1;
    }
    static object[] Capture59(int profile) {
        Reset();Put(null,669,new int[800]);
        MethodBase click=mod.ResolveMethod(0x0600043d);
        object panel=Blank(click.DeclaringType), src=Player(10,10,10);
        Put(panel,1067,10);Put(panel,1068,src);
        using(ListBox list=new ListBox()) {
            Put(panel,1072,list);
            foreach(int k in new[]{20,30,40})
                list.Items.Add(Activator.CreateInstance(mod.ResolveType(0x1b000004),new object[]{k,"D"+k}));
            click.Invoke(panel,new object[]{null,EventArgs.Empty});
            Check(Read(1272)==0 && Read(1375)==1 && Get(panel,1068)==src);
            object[] batch=(object[])list.Items[3];
            foreach(object p in batch) {
                Put(p,744,profile);
                Put(Get(p,737),724,profile);
            }
            return batch;
        }
    }
    // Controle positivo isolado. Nunca chamar 749 nos objetos do lote.
    static int[] Trace59(object p,int profile) {
        object copy=Blank(p.GetType());
        foreach(int f in new[]{725,726,727,728,729,735,736,737,738,741,742,744})
            Put(copy,f,Get(p,f));
        int[] log=new int[226];
        Put(null,669,log);Put(null,1272,0);
        mod.ResolveMethod(0x060002ed).Invoke(copy,null);
        Check(Read(1272)==226);
        int ptr=Convert.ToInt32(Get(p,729));
        int[] values=new int[1400];
        bool[] seen=new bool[1400];
        for(int j=4;j<226;j+=2) {
            int addr=log[j]-ptr;
            Check(addr>0 && addr%16==0);
            int r=addr/16;
            Check(!seen[r]);seen[r]=true;
            values[r]=log[j+1];
        }
        // Comparar a partição da v9 por posição com a da v11 por deslocamento.
        int[] hybrid={15,16,17,18,21,20,19,22,23,24,25,26,27,28,29,10,11,12,13,14};
        for(int j=2;j<113;j++) {
            int index=profile==1 && j>=10 && j<30?hybrid[j-10]:j;
            int offset=(log[2*j]-ptr)/16;
            Check(Group59(offset)==(offset==859?-1:Group57(index)));
        }
        Check(seen[764]==(profile==0) && seen[1293]==(profile==1));
        Check(seen[859] && seen[748] && seen[753]);
        return values;
    }
    sealed class Fault59:Exception {}
    static MethodBase reader59;
    static object readerInstance59;
    static int Read59(int value,int width,int step,int fault,int mode) {
        bool ok=step!=fault || mode!=0;
        int count=step!=fault || mode==0?width:mode==1?0:mode==2?width-1:width+1;
        Put(null,1376,count);Put(null,1272,ok?1:0);
        object[] args={IntPtr.Zero,(uint)width,0};
        byte[] buffer=(byte[])reader59.Invoke(readerInstance59,args);
        int actual=(int)args[2];
        Check(actual==(ok?count:-1));
        if(buffer.Length!=width || actual!=width)throw new Fault59();
        return value;
    }
    static void Test59(int[][] initial,int profile,int mask,int fault,int mode,int focus) {
        int attempts=0,confirmed=0;
        bool stopped=false;
        int[][] bank=Array.ConvertAll(initial,x=>(int[])x.Clone());
        try {
            for(int d=1;d<=3;d++)for(int r=0;r<1400;r++) {
                int g=Group59(r);
                if(g<0 || (mask&(1<<g))!=0)continue;
                if((r>=1292 || (r>=756 && r<=775)) && (r>=1292)!=(profile==1))continue;
                int width=Width59(g);
                int inject=d==2 && g==focus?fault:-1;
                int wanted=Read59(initial[0][r],width,0,inject,mode);
                int old=Read59(initial[d][r],width,1,inject,mode);
                if(old==wanted)continue;
                if(Read59(bank[d][r],width,2,inject,mode)!=old)throw new Fault59();
                bank[d][r]=wanted;attempts++;
                if(Read59(bank[d][r],width,3,inject,mode)!=wanted)throw new Fault59();
                confirmed++;
            }
        } catch(Fault59) {stopped=true;}
        if(fault>=0) {
            Check(stopped && confirmed==1 && attempts==(fault==3?2:1));
            for(int k=0;k<1400;k++)Check(bank[0][k]==initial[0][k] && bank[3][k]==initial[3][k]);
            return;
        }
        int[] sizes={2,1,1,2,8,53,25,1,1,1,1,1,1,1,1};
        int expected=0;
        for(int i=0;i<15;i++)if((mask&(1<<i))==0)expected+=3*sizes[i];
        Check(!stopped && attempts==expected && confirmed==expected);
        for(int d=0;d<=3;d++)for(int r=0;r<1400;r++) {
            int g=Group59(r);
            Check(bank[d][r]==(g>=0 && (mask&(1<<g))==0?initial[0][r]:initial[d][r]));
        }
    }
    public static void Run059(byte[] image) {
        SelectImage(image,"7808755096a3ebdd1ebbc0962860d3830506e6efb35e062add42491be5fd5e0e");
        mod.ResolveMethod(0x060002ef).Invoke(null,new object[]{64});
        reader59=mod.ResolveMethod(0x06000583);
        readerInstance59=Blank(reader59.DeclaringType);
        foreach(int profile in new[]{0,1}) {
            object[] batch=Capture59(profile);
            Put(null,868,32);Put(null,869,48);
            foreach(int r in new[]{748,749,750,753})Put(null,r,16*r);
            for(int r=756;r<=775;r++)Put(null,r,16*r);
            for(int r=778;r<=864;r++)Put(null,r,16*r);
            for(int r=1292;r<=1313;r++)Put(null,r,16*r);
            object[][] keep=Array.ConvertAll(batch,p=>new[]{Get(p,739),Get(p,740),Get(p,743),Get(p,735),Get(p,736)});
            int[][] data=Array.ConvertAll(batch,p=>Trace59(p,profile));
            foreach(int m in new[]{0,32767,10922,21845})Test59(data,profile,m,-1,0,-1);
            for(int i=0;i<15;i++) {
                Test59(data,profile,1<<i,-1,0,-1);
                Test59(data,profile,32767^(1<<i),-1,0,-1);
            }
            foreach(int g in new[]{9,14,7})for(int step=0;step<4;step++)for(int mode=0;mode<4;mode++)
                Test59(data,profile,32767^(1<<g),step,mode,g);
            for(int i=0;i<4;i++) {
                int k=0;
                foreach(int f in new[]{739,740,743,735,736})
                    Check(Object.Equals(keep[i][k++],Get(batch[i],f)));
            }
            Console.WriteLine("A059 profile="+profile+" masks=34 faults=48 allExcluded=0 allowed=100");
        }
    }
}
