"""共用抓法：0 是進攻方（紅），1 是防守方（藍）；s=+1 左手、-1 右手"""
import os
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kf import *
G=lambda i,s,gap=.20,al=1.2:('b',i,'Spine2',al,(.85,0,.55*s),gap)            # 護臉
E_=lambda i,s:(i,'Spine2',(-.1,-1,.45*s)); F_=lambda i,s:(i,'Spine2',(.45,.85,-.25*s)); N_=lambda i,s:(i,'Spine2',(-.55,.2,-.8*s))
def gd(t,i,s,**k): return (t,G(i,s,**k),E_(i,s),F_(i,s),N_(i,s),0)
def thigh(t,s): # A 的手從外側扣到 B 大腿後面；s=+1 是 A 的左手（扣 B 右腿）
    b='RightUpLeg' if s>0 else 'LeftUpLeg'; o=-s
    return (t,('b',1,b,.72,(-.72,0,.7*o),.045),(0,'Spine2',(.2,-.5,1.*s)),(1,b,(-.66,.1,-.75*o)),(1,b,(.75,0,-.66*o)),.75)
def thigh2(t,s,al=.62): # 對方腿抬起來以後，手從外側托住大腿下面，手指順著大腿
    b='RightUpLeg' if s>0 else 'LeftUpLeg'; o=-s
    return (t,('b',1,b,al,(-.45,0,.9*o),.045),(0,'Spine2',(.1,-.4,1.*s)),(1,b,(-.3,.9,-.2*o)),(1,b,(.45,0,-.9*o)),.7)
def waist(t,s): o=-s; return (t,('b',1,'Hips',.7,(.05,0,o),.06),(0,'Spine2',(-.3,.1,1.*s)),(1,'Hips',(-.9,-.3,0)),(1,'Hips',(0,0,-o)),.8)
def air(t,i,s,x=.5,g=.25,al=.3): return (t,('b',i,'Spine2',al,(x,0,s),g),(i,'Spine2',(-.2,-.3,1*s)),(i,'Spine2',(.85,.3,.1*s)),(i,'Spine2',(-.2,-.5,-.8*s)),.5)
def onback(t,s,al=.4,x=.5): return (t,('b',0,'Spine2',al,(-1,0,-x*s),.03),(1,'Spine2',(.1,.1,1.*s)),(0,'Spine2',(0,-1,.2*s)),(0,'Spine2',(1,0,x*s)),.8)
def onhead(t,s): return (t,('b',0,'Head',.3,(-.55,0,-.85*s),.04),(1,'Spine2',(.2,-.5,1.*s)),(0,'Head',(-.5,.25,.85*s)),(0,'Head',(.8,0,.6*s)),.7)
def mat(t,x,z,s,i,d=(1,0,0)): return (t,('w',(x,.07,z)),(i,'Spine2',(-.3,.2,1*s)),d,(0,-1,0),.95)
