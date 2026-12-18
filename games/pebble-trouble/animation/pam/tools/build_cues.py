"""Write ../cues/animation_cues.json: the staged cues below, laid over the
placeholder cues and scene setups in cue_base.json, in the script's beat
order (order.json).

    python3 tools/build_cues.py        (from the pam folder, or anywhere)

The staged cues are written here, in Python, because they share helpers
(move, click, say, face) and the mouse's desk positions (X).  Edit this
file, not animation_cues.json.  A new beat in the script needs its
identifier added to order.json, and a placeholder in cue_base.json if it
is not staged here.  After running it: fountain2pam.py --project, then a
render, then make_timing.py (see ../README.md).
"""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]/"graph-theory-ai"/"animation"/"series"))
import make_cast
d=make_cast.designs()
base=json.load(open(HERE/'cue_base.json'))
def face(who,expr=None,view=None):
    return make_cast.attach_face(d,who,0.85,view or ("rside" if who=="adam" else "lside"),expr)
X={"setup_board":-1.80,"setup_show":-1.77,"setup_seed":-1.74,"setup_new_game":-1.70,"rest":-1.85,"library_a":-1.78,"library_b":-1.73,"stopped":-1.665,"button_compute":-1.60,"button_inspect":-1.52,
   # scene 1 (the chatbot's reply, the newsletter, the link to the game)
   "newsletter":-1.76,"newsletter_placed":-1.64,"pebble_trouble_link":-1.60}
def click(target,at):
    return {"action":"sound_cue","label":"click","x":X[target]+0.05,"y":-0.6,"font_size":18,"color":"#3c4350","frames":8,"at":at,"beat":"mouse.click."+target}
def move(to,frames,at,partial=False,**kw):
    x=X["stopped"] if partial=="end" else (X[to] if not partial else partial)
    return dict({"action":"prop_transition","prop":"mouse","attached":{"mode":"free","x":x,"y":-1.05},"frames":frames,"at":at,
                 "beat":"mouse.move."+to+(".partial" if partial else "")},**kw)
def say(who,text,line,at):
    return {"action":"say","who":who,"text":text,"line":line,"side":"left" if who=="adam" else "right","at":at}
staged={
 "s02.b01":{"scene":"scene2","note":"Close on Coins spent: the page is up.  In the room the two of them look at the screen; nothing is clicked yet.","steps":[
  {"action":"parallel","id":"s02.b01.look","frames":18,"do":[
   {"action":"wait","at":0,"frames":18,"beat":"screen.page_ready"}]}]},
 "s02.b02":{"scene":"scene2","note":"Eve chooses and Adam clicks: she points at the setup controls and keeps pointing while he sets The apprentice's board, then Pebbles show Nothing, and puts the pointer in the Seed box.  (The script has Eve choose; Adam has the mouse, and nobody takes it from him.)","steps":[
  {"action":"parallel","id":"s02.b02.setup","frames":50,"do":[
   {"action":"point","who":"eve","target":[0.2,1.3],"view":"side","stay":True,"frames_reach":5,"frames_hold":3,"at":0,"beat":"eve_points_setup"},
   move("setup_board",6,5),
   click("setup_board",13),
   {"action":"wait","at":18,"frames":1,"beat":"screen.board_chosen"},
   move("setup_show",5,21),
   click("setup_show",28),
   {"action":"wait","at":33,"frames":1,"beat":"screen.show_chosen"},
   move("setup_seed",5,35),
   click("setup_seed",42)]}]},
 "s02.b02a":{"scene":"scene2","note":"'Seed five.  I've seen how these dice fall.'  Adam types the 5 on her first two words, with his free hand, and takes it for nothing.  When she has finished he clicks New game; the board comes up, her arm drops and the pointer goes to where it waits.","steps":[
  {"action":"parallel","id":"s02.b02a.seed","frames":82,"do":[
   say("eve","Seed five. I've seen how these dice fall.","s02.b02.l12",at=2),
   {"action":"react","who":"adam","fragment":"hand_twitch_l","frames":4,"at":14,"beat":"key.5.setup_seed"},
   {"action":"wait","at":19,"frames":1,"beat":"screen.seed_is_5"},
   move("setup_new_game",5,54),
   click("setup_new_game",61),
   {"action":"morph","who":"eve","pose":"standing_side_left","frames":5,"at":63},
   {"action":"wait","at":70,"frames":1,"beat":"screen.board_appears"},
   move("rest",6,74)]}]},
 "s02.b02b":{"scene":"scene2","note":"'What are the rules?'  Adam shrugs the question at her.","steps":[
  {"action":"parallel","id":"s02.b02b.ask","do":[
   say("adam","What are the rules?","s02.b02.l06",at=11),
   {"action":"react","who":"adam","fragment":"shrug","frames":8,"at":11}]}]},
 "s02.b02c":{"scene":"scene2","note":"'Get the right answer.  Spend as few coins as you can.'  Eve points at the goal C on the first sentence and at Coins spent on the second.","steps":[
  {"action":"parallel","id":"s02.b02c.goal","do":[
   say("eve","Get the right answer. Spend as few coins as you can.","s02.b02.l07",at=11),
   {"action":"point","who":"eve","target":[-0.03, 1.54],"view":"side","stay":True,"frames_reach":5,"frames_hold":19,"at":11,"beat":"eve_points_goal"},
   {"action":"point","who":"eve","target":[0.65, 1.62],"view":"side","stay":True,"frames_reach":5,"frames_hold":3,"at":37,"beat":"eve_points_coins"}]}]},
 "s02.b02d":{"scene":"scene2","note":"'That's the goal.  What can I do?'  Eve's arm drops.  Adam nods at the goal, then shrugs the next question.","steps":[
  {"action":"parallel","id":"s02.b02d.what","do":[
   {"action":"morph","who":"eve","pose":"standing_side_left","frames":5,"at":0},
   say("adam","That's the goal. What can I do?","s02.b02.l08",at=11),
   {"action":"react","who":"adam","fragment":"nod","frames":4,"at":12},
   {"action":"react","who":"adam","fragment":"shrug","frames":8,"at":27}]}]},
 "s02.b02e":{"scene":"scene2","note":"'Load a pebble from the library.  Compute a new one, and that's when the dice roll.  Store it back.  One coin each.  Forget is free.'  Eve points at each thing as she names it: the Library column, then the Compute, Store and Forget buttons of row C.  Her hand stays on Store through 'One coin each.'","steps":[
  {"action":"parallel","id":"s02.b02e.moves","do":[
   say("eve","Load a pebble from the library. Compute a new one, and that's when the dice roll. Store it back. One coin each. Forget is free.","s02.b02.l09a",at=11),
   {"action":"point","who":"eve","target":[-0.86, 0.5],"view":"side","stay":True,"frames_reach":5,"frames_hold":24,"at":11,"beat":"eve_points_library"},
   {"action":"point","who":"eve","target":[0.77, 0.75],"view":"side","stay":True,"frames_reach":5,"frames_hold":33,"at":42,"beat":"eve_points_compute"},
   {"action":"point","who":"eve","target":[1.2, 0.75],"view":"side","stay":True,"frames_reach":5,"frames_hold":34,"at":82,"beat":"eve_points_store"},
   {"action":"point","who":"eve","target":[1.39, 0.75],"view":"side","stay":True,"frames_reach":5,"frames_hold":3,"at":123,"beat":"eve_points_forget"}]}]},
 "s02.b02f":{"scene":"scene2","note":"'Who checks my answer?'  Eve's arm drops.  Adam lifts his free hand toward the screen as he asks.","steps":[
  {"action":"parallel","id":"s02.b02f.who","do":[
   {"action":"morph","who":"eve","pose":"standing_side_left","frames":5,"at":0},
   say("adam","Who checks my answer?","s02.b02.l10",at=11),
   {"action":"constrain","id":"adam_asks","type":"joint_to_point","who":"adam","joint":"lwrist","point":[-1.9,0.9],"blend":4,"at":12}]}]},
 "s02.b02g":{"scene":"scene2","note":"'The inspector.  Two coins, and it never lies.'  Adam's hand goes down.  Eve points at the Inspect button of row C and keeps her hand there.","steps":[
  {"action":"release","id":"adam_asks"},
  {"action":"parallel","id":"s02.b02g.inspector","do":[
   {"action":"react","who":"adam","fragment":"nod","frames":4,"at":0},
   say("eve","The inspector. Two coins, and it never lies.","s02.b02.l11",at=11),
   {"action":"point","who":"eve","target":[1.0, 0.75],"view":"side","stay":True,"frames_reach":5,"frames_hold":3,"at":11,"beat":"eve_points_inspect"}]}]},
 "s02.b03":{"scene":"scene2","note":"Adam nudges the mouse: his pointer goes to the blue pebble A and hovers.","steps":[
  {"action":"parallel","id":"s02.b03.hover","frames":12,"do":[
   move("library_a",7,4)]}]},
 "s02.b03a":{"scene":"scene2","note":"'The goal is C.  The arrows say what it needs: A and B, both in memory.'  Eve points at C as she starts, traces the two arrows into it, and ends on the row C (goal), A + B, where her finger stays through the next two lines.","steps":[
  {"action":"parallel","id":"s02.b03a.trace","do":[
   {"action":"point","who":"eve","target":[-0.03,1.55],"view":"side","stay":True,"frames_reach":5,"frames_hold":15,"at":0,"beat":"eve_points_goal_c"},
   say("eve","The goal is C. The arrows say what it needs: A and B, both in memory.","s02.b03.l01b",at=3),
   {"action":"point","who":"eve","target":[-0.18,1.18],"view":"side","stay":True,"frames_reach":5,"frames_hold":9,"at":22,"beat":"eve_traces_arrows"},
   {"action":"point","who":"eve","target":[0.13,1.18],"view":"side","stay":True,"frames_reach":5,"frames_hold":9,"at":38},
   {"action":"point","who":"eve","target":[-1.08,0.78],"view":"side","stay":True,"frames_reach":5,"frames_hold":2,"at":54,"beat":"eve_points_row_c"}]}]},
 "s02.b04":{"scene":"scene2","note":"Eve lowers her arm.  Adam clicks blue A, moves to B and clicks it, and the copies cross to Memory.  He lifts his free hand toward the library column: they're still over there.","steps":[
  {"action":"parallel","id":"s02.b04.load","frames":46,"do":[
   {"action":"morph","who":"eve","pose":"standing_side_left","frames":5,"at":0},
   click("library_a",8),
   move("library_b",6,13),
   click("library_b",22),
   {"action":"wait","at":30,"frames":6,"beat":"screen.copies_arrive"},
   {"action":"constrain","id":"adam_points","type":"joint_to_point","who":"adam","joint":"lwrist","point":[-1.9,0.5],"blend":5,"at":38}]}]},
 "s02.b04a":{"scene":"scene2","note":"Adam's free hand drops and his mouse hand starts toward Compute.  (Eve leans in on her line, in s02.b04c, with the pointer already moving: his stop then follows from what she says.)","steps":[
   {"action":"release","id":"adam_points"},
   {"action":"parallel","id":"s02.b04a.reach","frames":10,"do":[
     {"action":"react","who":"adam","fragment":"nod","frames":4,"at":0},
     move("button_compute",8,2,partial=-1.70)]}]},
 "s02.b04c":{"scene":"scene2","note":"'Adam.  One in six it's wrong.  And nothing warns you.'  The pointer is still on its way.  Eve leans in from where she stands and puts a hand on the far end of the desk, looking at the screen, as she says his name.  He hesitates: the mouse stops short of Compute, by his own choice.  She does not touch him.","steps":[
   {"action":"parallel","id":"s02.b04c.hesitate","do":[
     move("button_compute",11,0,partial="end"),
     {"action":"morph","who":"eve","pose":"bow_left","frames":5,"at":0},
     say("eve","Adam. One in six it's wrong. And nothing warns you.","s02.b04a.l01a",at=2),
     {"action":"constrain","id":"eve_on_desk","type":"joint_to_point","who":"eve","joint":"rwrist","point":[1.0,-1.08],"blend":3,"at":3},
     {"action":"wait","frames":1,"at":11,"beat":"mouse.stop.begin"}]},
   face("adam","flat")]},
 "s02.b04b":{"scene":"scene2","note":"'I'll take it.'  Adam shrugs as he says it: the gamble is his.  Eve takes her hand off the desk and straightens (her arm goes back to the bow's own pose first, because the hand on the desk leaves it where the desk was).","steps":[
   {"action":"release","id":"eve_on_desk"},
   face("adam","wry"),
   {"action":"parallel","id":"s02.b04b.take_it","do":[
     say("adam","I'll take it.","s02.b04a.l02",at=11),
     {"action":"sequence","id":"eve_straightens","at":13,"beat":"mouse.stop.end","do":[
        {"action":"morph","who":"eve","pose":"bow_left","frames":2},
        {"action":"morph","who":"eve","pose":"offer_r_left","frames":4},
        {"action":"morph","who":"eve","pose":"standing_side_left","frames":4}]},
     {"action":"react","who":"adam","fragment":"shrug","frames":8,"at":13}]}]},
 "s02.b05":{"scene":"scene2","note":"Adam finishes the move to Compute and clicks; C.1 appears and he is pleased with it.","steps":[
   {"action":"parallel","id":"s02.b05.compute","frames":30,"do":[
     move("button_compute",6,2),
     click("button_compute",12),
     {"action":"wait","at":22,"frames":8,"beat":"screen.c1_appears"}]},
   face("adam","smile")]},
 "s02.b06":{"scene":"scene2","note":"Eve points at the Inspect button in row C, its price on it, and keeps pointing through her bet.","steps":[
   face("eve","wry"),
   {"action":"wait","frames":4},
   {"action":"point","who":"eve","target":[1.0,0.76],"view":"side","stay":True,"frames_reach":5,"frames_hold":3,"id":"s02.b06.inspect"}]},
 "s02.b07":{"scene":"scene2","note":"Adam moves to Inspect and clicks.  The inspector REJECTS C.1.  Adam starts, his hand comes off the mouse and he turns a fallen face to the audience; Eve folds her arms.  Hold on Adam, who then turns back to Eve.","steps":[
   {"action":"parallel","id":"s02.b07.inspect","frames":30,"do":[
     move("button_inspect",7,5),
     click("button_inspect",16),
     {"action":"wait","at":26,"frames":4,"beat":"screen.rejected"}]},
   {"action":"release","id":"adam_on_mouse"},
   face("adam","dismay","front"),
   face("eve","smile"),
   {"action":"parallel","id":"s02.b07.reaction","frames":28,"do":[
     {"action":"react","who":"adam","fragment":"startle","frames":6,"at":0,"beat":"adam_reacts"},
     {"action":"cross_arms","who":"eve","view":"side","stay":True,"frames_reach":5,"frames_hold":2,"at":2},
     {"action":"wait","at":8,"frames":20,"beat":"hold_on_adam"}]},
   face("adam","dismay")]},
 "s02.b07a":{"scene":"scene2","note":"'How'd you know?'  Adam, turned back to Eve, shrugs as he asks.","steps":[
   {"action":"parallel","id":"s02.b07a.how","do":[
     say("adam","How'd you know?","s02.b07.l04",at=8),
     {"action":"react","who":"adam","fragment":"shrug","frames":8,"at":8}]}]},
 "s02.b07b":{"scene":"scene2","note":"'You picked the seed!'  A beat while Adam works it out; then his arm comes up, pointing at Eve, as he says it.","steps":[
   {"action":"parallel","id":"s02.b07b.take","frames":16,"do":[
     {"action":"wait","at":0,"frames":16,"beat":"adam_works_it_out"}]},
   face("adam","flat"),
   {"action":"parallel","id":"s02.b07b.accuse","do":[
     {"action":"constrain","id":"adam_accuses","type":"joint_to_point","who":"adam","joint":"lwrist","point":[-1.3,1.0],"blend":3,"at":0,"beat":"adam_points_at_eve"},
     say("adam","You picked the seed!","s02.b07.l01",at=2)]}]},
 "s02.b07c":{"scene":"scene2","note":"'The inspector caught it. Worth its two coins?'  Adam's arm drops.  Eve unfolds her arms and opens her hands as she asks.","steps":[
   {"action":"release","id":"adam_accuses"},
   {"action":"parallel","id":"s02.b07c.worth","do":[
     {"action":"react","who":"adam","fragment":"nod","frames":4,"at":0,"beat":"adam_arm_drops"},
     {"action":"morph","who":"eve","pose":"palms_up_left","frames":5,"at":8},
     say("eve","The inspector caught it. Worth its two coins?","s02.b07.l02a",at=12)]}]}
}

# ── scene 1 ──────────────────────────────────────────────────────────────
# Each line of scene 1 has a beat note, so its cue speaks it.  The acting is
# timed to the line's sentences: S(line) is where each sentence starts in the
# recorded clip, and L(line) how long the clip is, in base frames (from
# audio_manifest.json and line_audio.json, so run make_audio.py first).
# Eve's pointing is aimed at SCREEN1, where layout.json proposes the things
# on scene 1's screen are, in stage units.
MANIFEST=json.load(open(HERE.parent/'audio_manifest.json'))["lines"]
AUDIO=json.load(open(HERE.parent/'line_audio.json'))["lines"]
def S(line): return [round(t*15) for t in MANIFEST[line]["sentences"]]
def L(line): return AUDIO[line]["frames"]
SCREEN1={k:v["stage"] for k,v in json.load(open(HERE.parent/'layout.json'))["scene1_points"].items() if k!="_about"}
KEYS=[-1.36,-0.86]            # where Adam's free hand types: just over the desk in front of him, as far as he reaches
KEYS2=[-1.36,-0.97]           # and down on the keys: the hand goes down or up at each key
def typing(strokes,first_at):
    """Adam's free hand goes to the keys, hops along them at each key
    (strokes: [(key, into, frame)]), and stays there; release adam_types_N
    (N = len(strokes)) afterwards."""
    out=[hand("adam_types_0",KEYS,first_at,3,beat="adam_hand_to_keys")]
    for i,(k,into,at) in enumerate(strokes):
        out+=[drop("adam_types_%d"%i,at-1),hand("adam_types_%d"%(i+1),KEYS2 if i%2==0 else KEYS,at-1,1),key(k,into,at)]
    return out
def beat(name,at,frames=1): return {"action":"wait","at":at,"frames":frames,"beat":name}
def key(k,into,at): return beat("key."+k+"."+into,at)
def hand(cid,point,at,blend=4,**kw): return dict({"action":"constrain","id":cid,"type":"joint_to_point","who":"adam","joint":"lwrist","point":point,"blend":blend,"at":at},**kw)
def drop(cid,at): return {"action":"release","id":cid,"at":at}
def pose(who,name,at,frames=5,**kw): return dict({"action":"morph","who":who,"pose":name,"frames":frames,"at":at},**kw)
def tic(who,fragment,at,frames,**kw): return dict({"action":"react","who":who,"fragment":fragment,"frames":frames,"at":at},**kw)
def point(target,at,hold,**kw): return dict({"action":"point","who":"eve","target":target,"view":"side","stay":True,"frames_reach":5,"frames_hold":hold,"at":at},**kw)
EVE_START=json.load(open(HERE.parent/'layout.json'))["scene1_eve"]["start_x"]   # behind Adam's chair
EVE_END=2.5                    # the right end of the desk, where scene 2 finds her
OVER_HIS_HEAD=[-0.47,3.6]     # the reply, aimed high: from behind Adam her arm goes over his head
def scene1():
    l04,l05,l03,l03c,l04a,l01b="s01.b01.l04","s01.b01.l05","s01.b03.l03","s01.b04.l03c","s01.b04.l04a","s01.b05.l01b"
    a=11; b=S(l05); c=S(l03); e=S(l03c); f=S(l04a); g=S(l01b)
    walk0=4+e[1]; walk1=4+L(l03c)-5          # she walks from her second sentence to the end of the line
    return {
 "s01.b01":{"scene":"scene1","note":"The chatbot's reply is up: CHESS CLUB MEETS FRIDAY.  Adam, at the mouse, is pleased with it.  Eve stands behind his chair, leans in with her hands together, and reads over his shoulder.  She touches nobody.","steps":[
  face("adam","smile"),
  {"action":"parallel","id":"s01.b01.reads","frames":34,"do":[
   beat("screen.reply_up",0),
   pose("eve","shoo",6,6,beat="eve_leans_in"),
   {"action":"constrain","id":"eve_hand_r","type":"joint_to_point","who":"eve","joint":"rwrist","point":[EVE_START+0.75,-0.55],"blend":5,"at":6},
   {"action":"constrain","id":"eve_hand_l","type":"joint_to_point","who":"eve","joint":"lwrist","point":[EVE_START+0.72,-0.6],"blend":5,"at":6},
   tic("adam","nod",22,4,beat="adam_reads")]}]},
 "s01.b01a":{"scene":"scene1","note":"'Chess club's Friday.'  Adam lifts his free hand at the reply as he reads it out.","steps":[
  {"action":"parallel","id":"s01.b01a.friday","do":[
   say("adam","Chess club's Friday.",l04,at=3),
   hand("adam_shows",[-1.5,0.35],3,beat="adam_shows_reply")]}]},
 "s01.b01b":{"scene":"scene1","note":"'Thursday.  Hit Find.'  Adam's hand goes down.  Behind him Eve straightens and shakes her head on 'Thursday'; on 'Hit Find' she points past him at the screen, over his head, and keeps pointing.  Then his smile goes.","steps":[
  {"action":"release","id":"adam_shows"},
  {"action":"parallel","id":"s01.b01b.thursday","do":[
   tic("adam","nod",0,4),
   drop("eve_hand_r",a-2),drop("eve_hand_l",a-2),
   pose("eve","standing_side",a-2,4),
   dict(say("eve","Thursday. Hit Find.",l05,at=a),side="left"),
   tic("eve","head_shake",a+3,8,beat="eve_shakes_head"),
   point(OVER_HIS_HEAD,a+b[1]-2,3,beat="eve_points_screen")]},
  face("adam","flat")]},
 "s01.b02":{"scene":"scene1","note":"Eve's arm drops.  Adam takes hold of the school newsletter, drags it up beside the reply and lets go, then rolls through it: pages of it.  Eve watches over his shoulder, chin in hand.","steps":[
  {"action":"parallel","id":"s01.b02.newsletter","frames":50,"do":[
   pose("eve","standing_side",0),
   move("newsletter",6,3),
   beat("mouse.down.newsletter",11),
   move("newsletter_placed",10,14),
   beat("mouse.up.newsletter_placed",26),
   beat("screen.newsletter_beside_reply",28),
   pose("eve","chin_hand",30,beat="eve_watches"),
   beat("mouse.scroll.newsletter",31,14),
   beat("screen.pages_scrolled",45)]}]},
 "s01.b03":{"scene":"scene1","note":"Adam tries Find: his free hand goes to the keys, Ctrl+F, 'chess', Enter.  One match: THURSDAY.  He starts, and his face falls; behind him Eve folds her arms.  Hold for the insert: the newsletter's THURSDAY beside the reply's FRIDAY.","steps":[
  {"action":"parallel","id":"s01.b03.find","frames":36,"do":[
   *typing([("ctrl_f","newsletter",5),("c","find_box",13),("h","find_box",16),("e","find_box",19),("s","find_box",22),("s","find_box",25),("enter","find_box",30)],0),
   beat("screen.find_box_opens",8),
   beat("screen.one_match",34)]},
  {"action":"release","id":"adam_types_7"},
  face("adam","dismay"),
  face("eve","wry","rside"),
  {"action":"parallel","id":"s01.b03.thursday","frames":30,"do":[
   tic("adam","startle",0,6,beat="adam_sees_thursday"),
   {"action":"cross_arms","who":"eve","view":"side","stay":True,"frames_reach":5,"frames_hold":2,"at":3},
   beat("screen.insert_thursday_friday",10,20)]}]},
 "s01.b03a":{"scene":"scene1","note":"'Why do these things hallucinate?  The computer's got tons of memory.  I gave it the whole newsletter.'  Adam shakes his head on the question, lifts his free hand at the computer on the second sentence and at the newsletter on the third.  Eve, arms folded behind him, nods once.","steps":[
  {"action":"parallel","id":"s01.b03a.why","do":[
   say("adam","Why do these things hallucinate? The computer's got tons of memory. I gave it the whole newsletter.",l03,at=5),
   tic("adam","head_shake",7,8,beat="adam_shakes_head"),
   hand("adam_computer",[-1.5,0.3],5+c[1]+1,beat="adam_points_computer"),
   drop("adam_computer",5+c[2]-1),
   hand("adam_newsletter",[-1.42,0.8],5+c[2],beat="adam_points_newsletter"),
   tic("eve","nod",5+c[2]+10,4)]}]},
 "s01.b04":{"scene":"scene1","note":"Adam's hand drops and he shrugs.  Behind him Eve unfolds her arms.  Adam keeps the mouse: nobody hands it over, in this scene or the next.","steps":[
  {"action":"release","id":"adam_newsletter"},
  {"action":"parallel","id":"s01.b04.shrug","frames":18,"do":[
   tic("adam","shrug",0,8,beat="adam_shrugs"),
   pose("eve","standing_side",6)]},
  face("adam","flat"),
  face("eve","flat","rside")]},
 "s01.b04a":{"scene":"scene1","note":"'Because it wasn't finding, it was writing.  A piece at a time, from what it can hold at once.  That's its context window.  The new ones hold a lot.'  Behind Adam, Eve shakes her head on 'wasn't finding' and points past him at the reply on 'writing'.  From the second sentence she walks round the desk on the audience's side, in front of Adam and then of the screen, talking; she reaches the right end of the desk as the line ends and turns to face him.  Adam nods after the first sentence and the third.","steps":[
  {"action":"parallel","id":"s01.b04a.because","do":[
   dict(say("eve","Because it wasn't finding, it was writing. A piece at a time, from what it can hold at once. That's its context window. The new ones hold a lot.",l03c,at=4),bubble_scale=0.85),
   tic("eve","head_shake",4,8,beat="eve_shakes_head"),
   point(OVER_HIS_HEAD,4+19,e[1]-19-5-2,beat="eve_points_reply"),
   tic("adam","nod",4+e[1]-6,4),
   {"action":"walk_to","who":"eve","x":EVE_END,"frames":walk1-walk0,"at":walk0,"beat":"eve_walks_round"},
   tic("adam","nod",4+e[3]-7,4),
   {"action":"turn","who":"eve","pose":"standing_side_left","frames":4,"at":walk1,"beat":"eve_arrives"}]},
  face("eve","flat")]},
 "s01.b04b":{"scene":"scene1","note":"'But the whole thing fits.  How'd it get Friday?'  Eve, at the right end of the desk now, faces him.  Adam lifts his free hand at the newsletter on 'the whole thing', drops it and shrugs the question.","steps":[
  {"action":"parallel","id":"s01.b04b.but","do":[
   say("adam","But the whole thing fits. How'd it get Friday?",l04a,at=a),
   hand("adam_whole",[-1.42,0.8],a,beat="adam_points_newsletter"),
   drop("adam_whole",a+f[1]-3),
   tic("adam","shrug",a+f[1],8,beat="adam_asks_how")]}]},
 "s01.b05":{"scene":"scene1","note":"Eve thinks, chin in hand; then points at the link to the game at the top of the screen: open that.  Adam moves the pointer to it and clicks: a new tab, and the title PEBBLE TROUBLE fills the screen.","steps":[
  {"action":"parallel","id":"s01.b05.tab","frames":48,"do":[
   pose("eve","chin_hand_left",0,beat="eve_thinks"),
   point(SCREEN1["pebble_trouble_link"],14,3,beat="eve_points_link"),
   move("pebble_trouble_link",7,20),
   click("pebble_trouble_link",29),
   beat("screen.title_fills",35,13)]},
  face("eve","smile")]},
 "s01.b05a":{"scene":"scene1","note":"'I don't know.  Here's a game that'll help.'  Eve opens her hands on 'I don't know', then points at the title.  Adam nods; the pointer goes to where it waits; her arm comes down, and scene 2 finds them so.","steps":[
  {"action":"parallel","id":"s01.b05a.game","do":[
   pose("eve","palms_up_left",3,beat="eve_does_not_know"),
   say("eve","I don't know. Here's a game that'll help.",l01b,at=6),
   point(SCREEN1["title"],6+g[1],L(l01b)-g[1]-5-4,beat="eve_points_title"),
   move("rest",6,6+g[1]+8),
   tic("adam","nod",6+L(l01b)-8,4),
   pose("eve","standing_side_left",6+L(l01b)+1)]},
  face("adam","wry")]}}
staged.update(scene1())
# Scene 1 opens with Eve behind Adam's chair, facing the screen (the room's
# own start, staging.json, has her at the right end of the desk facing him).
for st in base["scenes"]["scene1"]["before"]:
    # depth: Eve is nearer the audience than Adam and the desk in this scene, so
    # that all of her passes in front of them when she walks round (two dressed
    # figures at one depth interleave: her arm over him, the rest of her under)
    if st.get("who")=="eve" and st.get("action")=="fade_in": st.update(x=EVE_START,pose="standing_side",depth=0.5)
    if st.get("who")=="eve" and st.get("action")=="attach_face": st["view"]="rside"
cues=dict(base["cues"]); cues.update(staged)
# keep script order
order=json.load(open(HERE/'order.json'))
cues={k:cues[k] for k in order}
# after rejection the mouse hand is free: scene 2's later beats still expect it; put it back in s02.b08 placeholder
out={"cue_format":1,"_about":[
 "Choreography for the Pebble Trouble film, keyed by the beat notes of ../../script.fountain (Draft 8).  scene1 to scene4 are the script's four scene headings.",
 "Staged so far: scene 1 (s01.b01 to s01.b05a, eleven beats) and s02.b01 to s02.b07c (twenty-one beats).  Every other beat has a PLACEHOLDER cue that holds the picture for a second, so that the project compiles with every line voiced and the staged beats can be watched in place.",
 "Most lines of dialogue are not cued: each is the say step PAM compiles from its [[line: ...]] note and line_audio.json, as long as its recorded clip, and a cue holds a pose, a pointing arm or a hand on a hand through the lines that follow it.  Nineteen lines have a beat note of their own (the six lines of scene 1: s01.b01a, s01.b01b, s01.b03a, s01.b04a, s01.b04b, s01.b05a; and s02.b02a to s02.b02g, s02.b03a, s02.b04c, s02.b04b, s02.b07a, s02.b07b, s02.b07c): their cues speak them with a say step that names the line, so the acting and the words share frames.",
 "The game is not drawn here.  Step beats name what the game footage must match: mouse.move.<target> on a move of the mouse (.partial: it stops short), mouse.click.<target> on a click, mouse.stop.begin and mouse.stop.end round Adam's hesitation before Compute, mouse.down.<target> and mouse.up.<target> round a drag, mouse.scroll.<target> while the wheel rolls, key.<key>.<target> on a key typed into a target, and screen.<event> where the screen must show something (copies_arrive, c1_appears, rejected).  make_timing.py turns them into ../mouse-choreography.json (scene 2) and ../mouse-choreography-scene1.json, the files shared with the screen footage.  So that it can, a staged cue is made of steps that take no time (release, attach_face) and timed blocks, and every beat is on a step written directly in a block.",
 "Faces: attach_face steps written with series/make_cast.py's attach_face(), so the head size is the design's."],
 "scenes":base["scenes"],"cues":cues}
json.dump(out,open(HERE.parent/'cues'/'animation_cues.json','w'),indent=1,ensure_ascii=False)
