"""Certify theta-source moments by outward integer arithmetic and monotone sums.

No zero table, RH, numerical quadrature library, or binary-float decision is used.
The written proof supplies monotonicity of K and K(t)<2 exp(-8 t^2).
"""
from pathlib import Path
from fractions import Fraction as F
from dataclasses import dataclass
import argparse, hashlib, json, time
DIGITS=80
SCALE=10**DIGITS

def need(value,message):
    if not value:raise ArithmeticError(message)
def ceildiv(a,b):return -((-a)//b)
@dataclass(frozen=True)
class I:
    lo:int
    hi:int
    def __post_init__(self):need(self.lo<=self.hi,'reversed interval')
    @staticmethod
    def exact(x):
        x=F(x);return I(x.numerator*SCALE//x.denominator,ceildiv(x.numerator*SCALE,x.denominator))
    def __add__(self,y):
        y=cv(y);return I(self.lo+y.lo,self.hi+y.hi)
    __radd__=__add__
    def __neg__(self):return I(-self.hi,-self.lo)
    def __sub__(self,y):return self+-cv(y)
    def __rsub__(self,y):return cv(y)+-self
    def __mul__(self,y):
        y=cv(y);p=[a*b for a in [self.lo,self.hi] for b in [y.lo,y.hi]]
        return I(min(p)//SCALE,ceildiv(max(p),SCALE))
    __rmul__=__mul__
    def __truediv__(self,y):
        y=cv(y);need(y.lo>0,'nonpositive denominator')
        lows=[a*SCALE//b for a in [self.lo,self.hi] for b in [y.lo,y.hi]]
        highs=[ceildiv(a*SCALE,b) for a in [self.lo,self.hi] for b in [y.lo,y.hi]]
        return I(min(lows),max(highs))
    def __pow__(self,n):
        need(type(n) is int and n>=0,'bad power');r=cv(1)
        for _ in range(n):r=r*self
        return r
    def exp(self):
        if self.hi<0:return cv(1)/(-self).exp()
        need(self.lo>=0,'exp interval straddles zero')
        x=self;k=0
        while x.hi>SCALE:x=x/2;k+=1
        term=total=cv(1)
        for n in range(1,141):term=term*x/n;total=total+term
        remainder=(term*x/141)/(1-x/142)
        total=I(total.lo,total.hi+remainder.hi)
        for _ in range(k):total=total*total
        return total
    def record(self):return [str(self.lo)+'e-'+str(DIGITS),str(self.hi)+'e-'+str(DIGITS)]
def cv(x):return x if isinstance(x,I) else I.exact(x)
def atan_reciprocal(n,terms=140):
    val=sum((F((-1)**k,(2*k+1)*n**(2*k+1)) for k in range(terms)),F(0))
    rem=F((-1)**terms,(2*terms+1)*n**(2*terms+1));a,b=sorted([val,val+rem])
    return I(cv(a).lo,cv(b).hi)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--cells',type=int,default=8192);ap.add_argument('--output',type=Path,default=Path(__file__).with_name('source_moments_certificate.json'));a=ap.parse_args()
    need(a.cells>=128,'too few requested cells');start=time.time()
    pi=16*atan_reciprocal(5)-4*atan_reciprocal(239)
    need(pi.lo>3*SCALE and pi.hi<cv(F(22,7)).lo,'pi elementary bounds')
    curvature=F(13184)*F(3,8)**9+F(172)*3**8*F(3,8)**24
    need(curvature<2,'relative curvature budget')
    need(F(4,3)**8*F(3,8)**21<F(1,2),'curvature tail ratio')
    tail_factor=F(324)*F(3,8)**24
    need(F(4,3)**4*F(3,8)**21<F(1,2),'source tail ratio')
    T=F(2);dx=T/a.cells;step2=cv(2*dx).exp();step_half=cv(dx/2).exp()
    etwo=ehalf=cv(1);values=[]
    for i in range(a.cells+1):
        X=pi*etwo;eneg=(-X).exp()
        first=4*ehalf*X*(2*X-3)*eneg
        second=4*ehalf*(4*X)*(8*X-3)*eneg**4
        prefix=first+second;tail=cv(tail_factor)*first
        values.append(I(prefix.lo,prefix.hi+tail.hi))
        etwo=etwo*step2;ehalf=ehalf*step_half
    moments={}
    tail_budget=cv(4*F(3,8)**32)
    for j in [0,2,4]:
        lower=upper=cv(0)
        for i in range(a.cells):
            lo=F(i)*dx;hi=lo+dx
            lower=lower+cv(dx*lo**j)*values[i+1]
            upper=upper+cv(dx*hi**j)*values[i]
        moments[j]=I(2*lower.lo,2*upper.hi+tail_budget.hi)
    B0,B2,B4=(moments[j] for j in [0,2,4])
    A=B0*B2;V=B0*B4-B2**2
    need(V.lo>0,'second lag moment positivity')
    central=A-V/8
    need(central.lo>cv(F(9,200)).hi,'9/200 floor not certified')
    out={'schema':'public-theta-source-moments-v1','method':'outward fixed-point integer intervals; monotone rectangle enclosure','arithmetic_digits':DIGITS,'cells':a.cells,'integration_interval':['0','2'],'source_terms_retained':2,'higher_source_terms_relative_upper':str(tail_factor),'source_tail_argument':'sum_{n>=3}2n^4 exp(-3(n^2-1)) <=324(3/8)^24; multiply by K1','integration_tail_upper_each_moment':str(4*F(3,8)**32),'integration_tail_argument':'K(t)<2 exp(-8t^2); 4 integral_2^infinity t^j exp(-8t^2)dt <4 exp(-32)<4(3/8)^32, j=0,2,4','pi_interval':pi.record(),'relative_curvature_upper':str(curvature),'moments':{'B'+str(j):moments[j].record() for j in moments},'m0_at_zero_interval':A.record(),'g0_second_lag_moment_interval':V.record(),'half_band_lower_expression_interval':central.record(),'conservative_central_floor':'9/200','floor_relation':'m0(x)>9/200 for |x|<=1/2; under RH this holds for mq at every q>=0','RH_used_for_moment_computation':False,'required_written_premises':['exact source and Fourier normalization F=2Xi','K even, positive and decreasing on [0,infinity)','K(t)<2exp(-8t^2)','m0 Fourier representation and exact source-moment identities'],'no_zero_data':True,'no_Lean_execution':True,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'status':'PASS','cells':a.cells,'floor':'9/200','central_lower_expression_interval':central.record(),'elapsed_seconds':round(time.time()-start,3)}))
if __name__=='__main__':main()
