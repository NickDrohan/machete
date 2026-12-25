// Independent BT4 reader. No teacher or TB access.
// mode 1 emits marked held-out rows, mode 2 omits them at the game boundary.
#include "chess.hpp"

#include <unordered_map>
#include <cstring>
#include <cstdio>
#include <stdexcept>
#include <cstdint>
using namespace chess;
using U=uint64_t; using B=uint8_t;
using PT=PieceType;
static std::unordered_multimap<U,int> opening;

static int be(const B*p){return int(p[0])*256+p[1];}
static void check(bool ok){if(!ok) throw std::runtime_error("invalid BINP history");}
static int sign16(int v){return (v>>1)^-(v&1);}
static Move movecode(int f,int t,int promo,int kind){
    Square from(f),to(t);
    if(kind==1)return Move::make<Move::PROMOTION>(from,to,PT(PT::underlying(1+promo)));
    if(kind==2)return Move::make<Move::CASTLING>(from,to);
    if(kind==3)return Move::make<Move::ENPASSANT>(from,to);
    return Move::make<Move::NORMAL>(from,to);
}
extern "C" int setup(const B*book,int len,const char*path){
    if(Board().hash()!=0x463b96181691fc9cULL || len!=8000)return -1;
    for(int i=0;i<len;i+=16){
        U h;memcpy(&h,book+i,8);
        if(be(book+i+10))opening.emplace(__builtin_bswap64(h),be(book+i+8));
    }
    return opening.size();
}
static bool covered(const Board& b){
    auto it=opening.equal_range(b.hash());
    for(auto p=it.first;p!=it.second;++p){
        int v=p->second,f=v>>6&63,t=v&63,promo=v>>12&7;
        auto piece=b.at(Square(f)).type();
        int kind=promo?1:piece==PT::KING&&abs(f-t)>1?2:
          piece==PT::PAWN && b.enpassantSq()==Square(t)?3:0;
        if(b.isLegal(movecode(f,t,promo-1,kind)))return true;
    }
    return false;
}
struct Bits{
    const B *p; int at,end;
    int get(int n){
        if(!n)return 0;
        check(n<=8&&at+n<=end);
        unsigned v=p[at>>3]<<8;
        if((at&7)+n>8)v+=p[(at>>3)+1];
        v>>=16-(at&7)-n;at+=n;return v&((1<<n)-1);
    }
    int idx(int count){
        check(count>0);
        int i=get(count==1?0:32-__builtin_clz(count-1));check(i<count);return i;
    }
    int delta(){
        int v=0;
        for(int j=0;j<16;j+=4){
            int u=get(5);v|=(u&15)<<j;
            if(u<16)return sign16(v);
        }
        throw std::runtime_error("bad score");
    }
};
static int selectbit(U v,int n){
    while(n--)v&=v-1;
    check(v!=0);return __builtin_ctzll(v);
}
static Move decode(const Board& b,Bits& bits){
    Color c=b.sideToMove();U ours=b.us(c).getBits();
    int f=selectbit(ours,bits.idx(__builtin_popcountll(ours)));
    Square sq(f);
    auto type=b.at(sq).type();U to=0;
    if(type==PT::PAWN){
        U them=b.us(~c).getBits();
        auto ep=b.enpassantSq();
        if(ep!=Square::NO_SQ)them|=1ULL<<ep.index();
        to=attacks::pawn(c,sq).getBits()&them;
        int dir=c==Color::WHITE?8:-8;int a=f+dir;
        check(a>=0&&a<64);
        if(!(b.occ().getBits()>>a&1)){
            to|=1ULL<<a;
            if(f/8==(dir==8?1:6)&&!(b.occ().getBits()>>(a+dir)&1))to|=1ULL<<(a+dir);
        }
        bool promote=(a<8 || a>=56);
        int i=bits.idx(__builtin_popcountll(to)*(promote?4:1));
        int t=selectbit(to,promote?i/4:i);
        return movecode(f,t,i%4,promote?1:Square(t)==ep?3:0);
    }
    if(type==PT::KING){
        to=attacks::king(sq).getBits()&~ours;
        int n=__builtin_popcountll(to);
        using S=Board::CastlingRights::Side;auto cr=b.castlingRights();
        int lc=cr.has(c,S::QUEEN_SIDE),sc=cr.has(c,S::KING_SIDE);
        int i=bits.idx(n+lc+sc);
        if(i>=n)return movecode(f,(f&56)+((i==n&&lc)?0:7),0,2);
        return movecode(f,selectbit(to,i),0,0);
    }
    to=(type==PT::KNIGHT?attacks::knight(sq):type==PT::BISHOP?attacks::bishop(sq,b.occ()):
        type==PT::ROOK?attacks::rook(sq,b.occ()):attacks::queen(sq,b.occ())).getBits()&~ours;
    return movecode(f,selectbit(to,bits.idx(__builtin_popcountll(to))),0,0);
}
struct Row{int16_t x[64],q,phase,meta,held;};
static_assert(sizeof(Row)==136);
extern "C" int row_bytes(){return sizeof(Row);}
static void features(Row& r,Board& b,int q){
    int n=b.occ().count(),stm=int(b.sideToMove());
    int flip[2]={int(b.kingSq(Color::WHITE).index()&4?7:0),int(b.kingSq(Color::BLACK).index()&4?63:56)};
    auto occ=b.occ();int j=0;
    while(occ){
        int s=occ.pop(),pc=int(b.at(Square(s)).internal());
        r.x[j]=((pc+6*stm)%12)*64+(s^flip[stm]);
        r.x[32+j]=((pc+6*(1-stm))%12)*64+(s^flip[1-stm]);++j;
    }
    for(;j<32;j++)r.x[j]=r.x[32+j]=768;
    bool queens=bool(b.pieces(PT::QUEEN));
    r.q=q; r.phase=queens?(n>=28?0:1):2; r.meta=n+64*queens; r.held=0;
}
extern "C" int replay(const B*data,int bytes,Row*out,int cap,int64_t*count,int hold,int16_t *audit,int limit,uint32_t*history,int hcap){
    int used=0;
    int offset=0,w=0;
    const auto standard=Board::Compact::encode(Board());
    try{
        while(offset<bytes){
            check(offset+34<=bytes);
            const B*p=data+offset;
            PackedBoard z;memcpy(z.data(),p,8);
            auto conv=[](int pc){return pc<12?(pc/2+6*(pc&1)):pc;};
            for(int i=8;i<24;++i)z[i]=(conv(p[i]&15)<<4)+conv(p[i]>>4);
            bool init=(be(p+28)&16383)==0 && be(p+30)==0 && z==standard;
            int len=be(p+32);
            count[0]++;count[1]+=!init;count[2]+=len+1;
            if(!init)count[18]+=len+1;
            offset+=34;
            if(!init&&!len)continue;
            Board b=init?Board():Board::Compact::decode(z);
            int code=be(p+24),q=sign16(be(p+26)),start=-1;
            int outcome=sign16(be(p+28)>>14);
            auto m=movecode(code>>8&63,code>>2&63,code&3,code>>14);
            Bits bits{data,offset*8,bytes*8}; int before=w;
            U key=0xcbf29ce484222325ULL;
            uint32_t* span=nullptr;
            if(init && history){
                int idx=count[0]-count[1]-1;
                check(idx>=0 && idx<hcap && hold==1);
                span=history+idx*27;
                span[0]=before;
                span[2]=len>=23?24:len+1;
            }
            for(int k=0;k<=len;++k){
                if(k){m=decode(b,bits);q=int16_t(-q+bits.delta());outcome=-outcome;}
                if(init){
                    check(b.isLegal(m));
                    check(outcome>=-1 && outcome<=1);
                    if(used<limit) audit[used++]=q;
                    count[11]+=abs(q)>32000;
                    count[12]+=q==32767;
                    count[13]+=q==-32768;
                    if(k<24){
                        key=(key^m.move())*1099511628211ULL;
                        if(span)span[3+k]=m.move();
                    }
                    if(start<0&&!covered(b))start=k;
                    if(start<0)count[3]++;
                    else if(abs(q)>32000)count[4]++;
                    else if(b.inCheck()||b.halfMoveClock()>=150||b.isInsufficientMaterial()||b.isRepetition(4))count[5]++;
                    else{
                        check(w<cap && start>0 && k-start<=32767);
                        features(out[w],b,q);
                        // Preserve the actual-side features and score. This flag is
                        // solely for an optional, synthetic null-turn auxiliary loss.
                        if(b.halfMoveClock()<98 && b.enpassantSq()==Square::NO_SQ){
                            b.makeNullMove();
                            if(!b.inCheck() && movegen::anylegalmoves(b))out[w].meta+=512;
                            b.unmakeNullMove();
                        }
                        out[w++].meta+=128*(1+outcome);
                    }
                }
                if(k<len)b.makeMove<true>(m);
            }
            if(span)span[1]=w;
            if(hold && ((key^(key>>32))&1023)==0){
                count[6]+=w-before;
                count[21]+=(w>before);
                if(hold==2) w=before;
                else for(int i=before;i<w;i++)out[i].held=1;
            }else{
                count[7]+=w-before;
                count[20]+=(w>before);
                for(int i=before;i<w;i++){
                    count[8+out[i].phase]++;
                    int wd=(out[i].meta>>7)&3;
                    count[14+wd]++;
                    count[17]+=out[i].meta>>9;
                    int qresult=out[i].q*(wd-1);
                    count[22]+=qresult>12000;
                    count[23]+=qresult< -12000;
                }
            }
            offset=(bits.at+7)/8;
        }
        check(offset==bytes);count[19]++;return w;
    }catch(const std::exception&e){fprintf(stderr,"byte %d: %s\n",offset,e.what());return -1;}
}
