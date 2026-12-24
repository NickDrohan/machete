#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#define N 7
int main(int argc,char **argv){
    uint64_t *table[N],*pair[N],n=0,hits[N]={0},two[N]={0},empty[N]={0};
    for(int j=0;j<N;j++)pair[j]=calloc(1ULL<<(j+16),sizeof(uint64_t)),table[j]=calloc(1ULL<<(j+16),sizeof(uint64_t));
    for(int j=0;j<N;j++)if(!pair[j]||!table[j])return 4;
    for(int i=1;i<argc;i++){
        FILE *f=fopen(argv[i],"rb");
        uint64_t header[5],k;
        if(!f||fread(header,8,5,f)!=5)return 2;
        for(size_t q=0;q<header[0];q++){
            if(fread(&k,8,1,f)!=1||!k)return 3;
            n++;
            for(int j=0;j<N;j++){
                size_t mask=(1ULL<<(16+j))-1;
                size_t ix=k&mask;
                uint64_t *t=table[j];
                uint64_t *p=pair[j]+2*(ix&(mask>>1));
                if(p[0]==k||p[1]==k)two[j]++;
                else{p[1]=p[0];p[0]=k;}
                if(t[ix]==k){hits[j]++;continue;}
                if(!t[ix])empty[j]++;
                t[ix]=k;
            }
        }
        fclose(f);
    }
    printf("%llu",(unsigned long long)n);
    for(int j=0;j<N;j++)printf(" %llu %llu %llu",(unsigned long long)hits[j],(unsigned long long)two[j],(unsigned long long)empty[j]);
    puts("");
    return 0;
}
