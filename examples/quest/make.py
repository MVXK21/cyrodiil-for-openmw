"""Writes CyrodiilExampleQuest.omwaddon. You do not need this script to write quests: OpenMW-CS makes the same kind of file. It is here because
it shows, line by line, what such a plugin has to contain. Run it with:  python make.py"""
import struct,os
GIVER=b'CYP_ped_00615d_15'   # Steady-Hand, a sailor in Leyawiin. Part of CyrodiilNPCs.omwaddon; IDs like this one never change
FRIEND=b'CYX_wades_softly'   # our own character. place.lua puts them into the world. Their faction, CYP_home_Leyawiin, lets them talk like everybody in Leyawiin
LETTER=b'CYX_letter';QUEST=b'CYX_Letter_Quest';TOPIC=b'letter for a friend'
def rec(t,*subs):
    b=b''.join(a.encode()+struct.pack('<I',len(c))+c for a,c in subs);return t.encode()+struct.pack('<III',len(b),0,0)+b
def text(s):return s.encode('cp1252')
number=0
def info(kind,words,who=None,when=(),then=None,extra=(),index=0):
    "One line of dialogue. when: conditions on the journal; then: script that runs when the line is said."
    global number,last;number+=1;i=b'CYX%d'%number;prev=last;last=i
    s=[('INAM',i+b'\0'),('PNAM',prev+b'\0'),('NNAM',b'\0'),('DATA',struct.pack('<iibbbb',kind,index,-1,-1,-1,0))]
    if who:s.append(('ONAM',who+b'\0')) # only this character says it
    s.append(('NAME',text(words)))
    for n,(op,value) in enumerate(when):s+=[('SCVR',b'%d4JX%s'%(n,{'=':b'0','>=':b'3','<':b'4'}[op])+QUEST),('INTV',struct.pack('<i',value))]
    s+=extra
    if then:s.append(('BNAM',text('\r\n'.join(then))))
    return rec('INFO',*s)
def dial(name,kind):
    global last;last=b'';return rec('DIAL',('NAME',name+b'\0'),('DATA',bytes([kind])))
JOURNAL,GREETING,TOPICS=4,2,0;J='Journal "%s" '%QUEST.decode();L='"%s"'%LETTER.decode();out=[]
# --- a letter, and somebody to give it to
out.append(rec('BOOK',('NAME',LETTER+b'\0'),('MODL',b'm\\Text_Note_02.nif\0'),('FNAM',b'Folded Letter\0'),('BKDT',struct.pack('<fiiii',.2,1,1,-1,0)),('ITEX',b'm\\Tx_note_02.tga\0'),
 ('TEXT',text('<DIV ALIGN="LEFT"><FONT COLOR="000000" SIZE="3" FACE="Magic Cards"><BR>\r\nThe boat is mended. Come and see it before the rains.<BR>\r\n'))))
out.append(rec('NPC_',('NAME',FRIEND+b'\0'),('FNAM',b'Wades-Softly\0'),('RNAM',b'Argonian\0'),('CNAM',b'Commoner\0'),('ANAM',b'CYP_home_Leyawiin\0'),('BNAM',b'b_n_argonian_m_head_02\0'),('KNAM',b'b_n_argonian_m_hair03\0'),
 ('NPDT',struct.pack('<hBBBxxxi',3,50,0,0,0)),('FLAG',struct.pack('<I',0x18)), # 0x10: level 3, let the game work out the rest
 ('NPCO',struct.pack('<i32s',1,b'common_shirt_02')),('NPCO',struct.pack('<i32s',1,b'common_pants_02')),
 ('AIDT',struct.pack('<HBBBxxxI',30,30,50,30,0)),('AI_W',struct.pack('<hhB8sB',128,5,0,bytes([60,20,10,0,0,0,0,0]),1))))
# --- the journal
out+=[dial(QUEST,JOURNAL),info(JOURNAL,'A Letter for a Friend',extra=[('QSTN',b'\1')]),
 info(JOURNAL,'Steady-Hand, a sailor in Leyawiin, gave me a letter for Wades-Softly, who can be found a few steps away along the water.',index=10),
 info(JOURNAL,'Wades-Softly has the letter. I should tell Steady-Hand.',index=20),
 info(JOURNAL,'I told Steady-Hand that the letter has arrived, and was paid for the walk.',index=30,extra=[('QSTF',b'\1')])]
# --- greetings: what each of them says first. The first line whose conditions fit is used
out+=[dial(b'Greeting 0',GREETING),
 info(GREETING,'You have dry feet and an honest face. I have a letter for a friend, and my ship leaves with the tide.',GIVER,[('<',10)]),
 info(GREETING,'The letter for a friend, is it still in your bag?',GIVER,[('>=',10),('<',20)]),
 info(GREETING,'You are back! What became of the letter for a friend?',GIVER,[('>=',20),('<',30)]),
 info(GREETING,'The tide is kind to you, friend.',GIVER,[('>=',30)]),
 info(GREETING,'Mind the wet stones. Is that a letter for a friend you are carrying?',FRIEND,[('>=',10),('<',20)]),
 info(GREETING,'Good water to you.',FRIEND)]
# --- the topic
out+=[dial(TOPIC,TOPICS),
 info(TOPICS,'Wades-Softly lives by the water, not far from here. Take this, and come back to tell me it arrived.',GIVER,[('<',10)],[J+'10','Player->AddItem '+L+' 1']),
 info(TOPICS,'Along the water, not far. You will know Wades-Softly by the quiet.',GIVER,[('>=',10),('<',20)]),
 info(TOPICS,'Then my heart sails lighter. Here, for your trouble.',GIVER,[('>=',20),('<',30)],[J+'30','Player->AddItem "gold_001" 50']),
 info(TOPICS,'The boat is mended! I will go before the rains. Tell Steady-Hand that the letter has arrived.',FRIEND,[('>=',10),('<',20)],['Player->RemoveItem '+L+' 1',J+'20'])]
# --- header: the files this one builds on. CyrodiilNPCs.omwaddon is needed because GIVER lives there
head=rec('TES3',('HEDR',struct.pack('<fI32s256sI',1.3,0,b'Starry Heart of Nirn',b'Example quest for modders',len(out))),
 *(x for m in(b'Morrowind.esm',b'CyrodiilNPCs.omwaddon') for x in(('MAST',m+b'\0'),('DATA',bytes(8)))))
f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'CyrodiilExampleQuest.omwaddon');open(f,'wb').write(head+b''.join(out));print(f,len(out),'records')
