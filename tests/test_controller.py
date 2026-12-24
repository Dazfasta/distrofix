"""What counts as a controller? Made-up USB devices: python3 tests/test_controller.py"""
import sys,os,tempfile; sys.dont_write_bytecode=True; os.environ["DISTROFIX_LANG"]="en"; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","src"))
import recipes.controller as c
c._pads=lambda:[]; bad=[]
def t(name,ifs,want,vid="046d"):
    c.USB=tempfile.mkdtemp(); d=c.USB+"/1-1"; os.mkdir(d); w=lambda p,x:open(p,"w").write(x+"\n"); w(d+"/idVendor",vid); w(d+"/idProduct","0001"); w(d+"/bDeviceClass","00"); w(d+"/product",name)
    for n,(k,su,p,drv,rep) in enumerate(ifs):
        i=f"{d}/1-1:1.{n}"; os.mkdir(i); w(i+"/bInterfaceClass",k); w(i+"/bInterfaceSubClass",su); w(i+"/bInterfaceProtocol",p)
        if drv: os.mkdir(i+"/driver")
        if rep: os.mkdir(i+"/0003:X"); open(i+"/0003:X/report_descriptor","wb").write(bytes.fromhex(rep))
    r=c.found(); got="driver" if r.fix else "mode" if "show up" in r.title else "none"; print("OK " if got==want else "WRONG",name,got); bad.append(name) if got!=want else None
H=lambda rep:("03","00","00",True,rep)
t("G560 Gaming Speaker",[("01","01","00",True,""),H("050c0901")],"none"); t("G502 HERO Gaming Mouse",[H("05010902"),H("05010906")],"none"); t("Razer Firefly V2",[H("05010902")],"none"); t("AURA LED Controller",[H("0672ff09")],"none"); t("Razer Chroma ARGB Controller",[H("05010902")],"none")
t("GameSir-G7 Pro",[H("050c0901")],"none"); t("Microsoft Wired Keyboard 600",[H("05010906")],"none"); t("8BitDo Retro Keyboard",[H("05010906")],"none"); t("xHCI Host Controller",[],"none")
t("Controller",[("ff","5d","01",False,"")],"driver"); t("Xbox Wireless Controller",[("ff","47","d0",False,"")],"driver"); t("Controller",[("ff","5d","01",True,"")],"mode"); t("Xbox 360 Wireless Receiver",[("ff","5d","81",True,"")],"none"); t("Xbox 360 Wireless Receiver",[("ff","5d","81",False,"")],"driver")
t("DualSense Wireless Controller",[H("05010905")],"mode"); t("Logitech Dual Action",[H("05010904")],"mode"); t("Pro Controller",[H("05010900")],"mode"); t("Extreme 3D pro",[H("05010904")],"mode")

sys.exit(bool(bad))
