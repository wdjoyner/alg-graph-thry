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
   "newsletter":-1.76,"newsletter_placed":-1.64,"pebble_trouble_link":-1.60,
   # the end of scene 2 (s02.b08 on): the other two buttons of row C, and Submit
   "button_store":-1.50,"button_forget":-1.47,"button_submit":-1.68}
def click(target,at):
    return {"action":"sound_cue","label":"click","x":X[target]+0.05,"y":-0.6,"font_size":18,"color":"#3c4350","frames":8,"at":at,"beat":"mouse.click."+target}
# The set specifies the rock's base, free transitions its center.
# Keep it on the desk throughout every horizontal move and drag.
MOUSE_CENTER_Y = -1.05 + 0.0631
def move(to,frames,at,partial=False,**kw):
    x=X["stopped"] if partial=="end" else (X[to] if not partial else partial)
    return dict({"action":"prop_transition","prop":"mouse","attached":{"mode":"free","x":x,"y":MOUSE_CENTER_Y},"frames":frames,"at":at,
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
# The frame (Draft 10): the room, or the game filling the frame.  A shot step
# is a camera marker in a timed block: a cut on its frame, or (push_in) a move
# of the camera onto the monitor that takes `frames`.  Its beat, shot.<kind>,
# is how make_timing.py lists the shots for the footage.  A dissolve is cut
# here on its first frame; its length (shot_frames) is the editor's.
SHOT_META={"board":{"framing":"insert","subject":"screen","move":"static","fit":"bounds","margin":0.0},
           "room":{"framing":"wide","subject":"wall","move":"static","fit":"bounds","margin":0.0}}
_shot_no=[0]
def shot(kind,at,transition="cut",frames=0):
    _shot_no[0]+=1
    s={"_subscene_marker":"shot%02d_%s"%(_shot_no[0],kind),"_shot_meta":dict(SHOT_META[kind],transition=transition),
       "at":at,"beat":"shot."+kind,"transition":transition}
    if transition=="push_in": s["frames"]=frames
    elif frames: s["shot_frames"]=frames
    return s
def hand(cid,point,at,blend=4,**kw): return dict({"action":"constrain","id":cid,"type":"joint_to_point","who":"adam","joint":"lwrist","point":point,"blend":blend,"at":at},**kw)
def drop(cid,at): return {"action":"release","id":cid,"at":at}
def pose(who,name,at,frames=5,**kw): return dict({"action":"morph","who":who,"pose":name,"frames":frames,"at":at},**kw)
def tic(who,fragment,at,frames,**kw): return dict({"action":"react","who":who,"fragment":fragment,"frames":frames,"at":at},**kw)
def point(target,at,hold,**kw): return dict({"action":"point","who":"eve","target":target,"view":"side","stay":True,"frames_reach":5,"frames_hold":hold,"at":at},**kw)
EVE_START=json.load(open(HERE.parent/'layout.json'))["scene1_eve"]["start_x"]   # behind Adam's chair
EVE_END=2.5                    # the right end of the desk, where scene 2 finds her
ON_MOUSE=[0,0.11]             # Adam's wrist over the mouse, from its center: 0.05 above its top (0.063), so
                              # the hand does not hide it.  The same in cue_base.json and scene3_cues.py.
def mouse_hand(at, previous, name, pressed):
    # Switch on the same frame. A gap releases the wrist to its unadjusted
    # stage height for one frame when Blender places the desk.
    # The button goes down on its marked frame and stays down through a drag.
    return [{"action":"release","id":previous,"at":at},
            {"action":"constrain","id":name,"type":"joint_to_prop",
             "who":"adam","joint":"rwrist","prop":"mouse",
             "point":[0,0.047] if pressed else ON_MOUSE,"blend":0,"at":at}]

OVER_HIS_HEAD=[-0.47,2.2]     # the reply, aimed as low as clears him: from behind Adam her arm goes over his
                              # head (its top is at y = 1.2, her hand 0.18 clear of it) and, carried on, meets the
                              # top left corner of the screen (17 degrees up; at 3.6 it was 32, and aimed at the
                              # picture on the wall)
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
   *mouse_hand(11, "adam_on_mouse", "adam_drag", True),
   beat("mouse.down.newsletter",11),
   move("newsletter_placed",10,14),
   beat("mouse.up.newsletter_placed",26),
   *mouse_hand(26, "adam_drag", "adam_after_drag", False),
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
   {"action":"walk_to","gait":"natural","who":"eve","x":EVE_END,"frames":walk1-walk0,"at":walk0,"beat":"eve_walks_round"},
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
   *mouse_hand(29, "adam_after_drag", "adam_click", True),
   click("pebble_trouble_link",29),
   *mouse_hand(31, "adam_click", "adam_after_click", False),
   beat("screen.title_fills",35,13)]},
  face("eve","smile")]},
 "s01.b05a":{"scene":"scene1","note":"'I don't know.  Here's a game that'll help.'  Eve opens her hands on 'I don't know', then points at the title.  Adam nods; the pointer goes to where it waits; her arm comes down, and scene 2 finds them so.  Then the camera pushes in on the monitor until the game fills the frame (two seconds).","steps":[
  {"action":"parallel","id":"s01.b05a.game","do":[
   pose("eve","palms_up_left",3,beat="eve_does_not_know"),
   say("eve","I don't know. Here's a game that'll help.",l01b,at=6),
   point(SCREEN1["title"],6+g[1],L(l01b)-g[1]-5-4,beat="eve_points_title"),
   move("rest",6,6+g[1]+8),
   tic("adam","nod",6+L(l01b)-8,4),
   pose("eve","standing_side_left",6+L(l01b)+1)],"frames":6+L(l01b)+6},
  face("adam","wry"),
  {"action":"parallel","id":"s01.b05a.push_in","frames":30,"do":[
   shot("board",0,"push_in",30)]}]}}
staged.update(scene1())
# ── the end of scene 2 (s02.b08 to s02.b11d) ─────────────────────────────
# Adam's hand came off the mouse at the rejection (s02.b07); he takes it
# again here and lets go for good after the last click.  Nothing before
# s02.b08 is touched.
BOARD={k:v["stage"] for k,v in json.load(open(HERE.parent/'layout.json'))["board_points"].items() if k!="_about"}
def scene2_end():
    l08,l09,l10,l10e,l11,l11e,l11s,l11w="s02.b08.l02","s02.b09.l01a","s02.b10.l01","s02.b10.l02","s02.b11.l01","s02.b11.l02","s02.b11.l03","s02.b11.l04"
    a=11; k=S(l08); o=S(l10); w=S(l11w)
    return {
 "s02.b08":{"scene":"scene2","note":"Eve's hands go down.  Adam takes the mouse again, moves to Forget in row C and clicks.  C.1 is gone; Coins spent stays at 5; A and B stay in Memory.  He nods.","steps":[
  face("eve"),
  {"action":"parallel","id":"s02.b08.forget","frames":36,"do":[
   pose("eve","standing_side_left",0),
   {"action":"constrain","id":"adam_on_mouse_again","type":"joint_to_prop","who":"adam","joint":"rwrist","prop":"mouse","point":ON_MOUSE,"blend":6,"at":0,"beat":"adam_takes_mouse"},
   move("button_forget",6,10),
   click("button_forget",19),
   beat("screen.c1_forgotten",25),
   tic("adam","nod",28,4)]}]},
 "s02.b08a":{"scene":"scene2","note":"'Keep A and B.  Try again.'  Adam lifts his free hand at the two pebbles still in Memory, and drops it on 'Try again'.  Eve nods.","steps":[
  {"action":"parallel","id":"s02.b08a.keep","do":[
   say("adam","Keep A and B. Try again.",l08,at=4),
   hand("adam_keeps",[-1.5,0.35],4,beat="adam_points_memory"),
   drop("adam_keeps",4+k[1]-1),
   tic("adam","nod",4+k[1],4),
   tic("eve","nod",4+k[1]+4,4)]}]},
 "s02.b09":{"scene":"scene2","note":"Adam moves to Compute and clicks: C.2 is in Memory.  He moves to Inspect and clicks: the inspector ACCEPTS C.2, and Coins spent is 8.  They both smile and he nods.  Hold for the insert: the mark on C.2 reads certified.","steps":[
  {"action":"parallel","id":"s02.b09.again","frames":48,"do":[
   move("button_compute",6,2),
   click("button_compute",11),
   beat("screen.c2_appears",21),
   move("button_inspect",7,26),
   click("button_inspect",36),
   beat("screen.accepted",46)]},
  face("adam","smile"),
  face("eve","smile"),
  {"action":"parallel","id":"s02.b09.accepted","frames":24,"do":[
   tic("adam","nod",0,4,beat="adam_pleased"),
   tic("eve","nod",3,4),
   beat("screen.insert_certified",6,18)]}]},
 "s02.b09a":{"scene":"scene2","note":"'Now I can submit.'  Adam is already moving to the Submit button as he says it.","steps":[
  {"action":"parallel","id":"s02.b09a.submit","do":[
   say("adam","Now I can submit.",l09,at=3),
   move("button_submit",7,8)]}]},
 "s02.b10":{"scene":"scene2","note":"Adam clicks Submit.  Nothing: the button is disabled.  He clicks again.  Nothing.  Eve folds her arms and waits.  He reads the hint beside the button: Store a pebble of C first.  His smile goes.","steps":[
  {"action":"parallel","id":"s02.b10.nothing","frames":22,"do":[
   click("button_submit",2),
   beat("screen.submit_disabled",8),
   click("button_submit",13),
   {"action":"cross_arms","who":"eve","view":"side","stay":True,"frames_reach":5,"frames_hold":2,"at":10}]},
  face("adam","flat"),
  face("eve","wry"),
  {"action":"parallel","id":"s02.b10.hint","frames":26,"do":[
   tic("adam","head_shake",0,8,beat="adam_puzzled"),
   beat("adam_reads_hint",8,18)]}]},
 "s02.b10a":{"scene":"scene2","note":"'Oh.  It wants a copy in the library.'  Adam nods on 'Oh' and lifts his free hand at the Library column.","steps":[
  {"action":"parallel","id":"s02.b10a.oh","do":[
   say("adam","Oh. It wants a copy in the library.",l10,at=3),
   tic("adam","nod",3,4),
   hand("adam_library",[-1.5,0.3],3+o[1]+2,beat="adam_points_library")]}]},
 "s02.b10b":{"scene":"scene2","note":"'The library's what you hand in.'  Adam's hand goes down.  Eve unfolds her arms and points at the Library column as she says it.","steps":[
  {"action":"release","id":"adam_library"},
  {"action":"parallel","id":"s02.b10b.hand_in","do":[
   tic("adam","nod",0,4),
   point(BOARD["library_column"],5,L(l10e)+a-5-5,beat="eve_points_library"),
   say("eve","The library's what you hand in.",l10e,at=a)]}]},
 "s02.b11":{"scene":"scene2","note":"Eve's arm drops.  Adam moves to Store and clicks: a pebble of C is in the Library, and Coins spent is 9.  He moves to Submit and clicks: the banner, The goal is reached, for 9 coins.  His free hand goes up at the banner; Eve nods, smiling.  The panel The pebbles turned over opens, and four seconds are held for the editorial replay of the two attempts (2 + 3 = 6, then 2 + 3 = 5).","steps":[
  {"action":"parallel","id":"s02.b11.store","frames":44,"do":[
   pose("eve","standing_side_left",0),
   move("button_store",6,2),
   click("button_store",11),
   beat("screen.c_stored",19),
   move("button_submit",7,23),
   click("button_submit",33),
   beat("screen.goal_reached",41)]},
  face("adam","smile"),
  face("eve","smile"),
  {"action":"parallel","id":"s02.b11.reached","frames":76,"do":[
   hand("adam_cheers",[-1.3,1.25],0,3,beat="adam_arm_up"),
   tic("eve","nod",3,4),
   beat("screen.panel_opens",8),
   drop("adam_cheers",14),
   tic("adam","nod",15,4),
   beat("screen.replay_begins",16,60)]}]},
 "s02.b11a":{"scene":"scene2","note":"'Nine coins to find out two plus three is five.'  Adam, wry, shrugs it.","steps":[
  face("adam","wry"),
  {"action":"parallel","id":"s02.b11a.nine","do":[
   say("adam","Nine coins to find out two plus three is five.",l11,at=4),
   tic("adam","shrug",6,8,beat="adam_shrugs")]}]},
 "s02.b11b":{"scene":"scene2","note":"'What did you get the first time?'  Eve opens her hands as she asks.","steps":[
  {"action":"parallel","id":"s02.b11b.first_time","do":[
   pose("eve","palms_up_left",a-3,beat="eve_asks"),
   say("eve","What did you get the first time?",l11e,at=a)]}]},
 "s02.b11c":{"scene":"scene2","note":"'Six.'  Adam's face falls as he says it.  Eve's hands go down.","steps":[
  face("adam","flat"),
  {"action":"parallel","id":"s02.b11c.six","do":[
   say("adam","Six.",l11s,at=a),
   pose("eve","standing_side_left",a+4)]}]},
 "s02.b11d":{"scene":"scene2","note":"'Wrong.  Just like Friday.'  Eve, smiling, shakes her head on 'Wrong' and wags a finger at him on 'Just like Friday'.  Then Adam's hand comes off the mouse and he turns a fallen face to the audience, as he did at the rejection; Eve folds her arms.  The finished game stays on the screen.","steps":[
  face("eve","smile"),
  {"action":"parallel","id":"s02.b11d.wrong","frames":a+L(l11w),"do":[
   say("eve","Wrong. Just like Friday.",l11w,at=a),
   tic("eve","head_shake",a,8,beat="eve_shakes_head"),
   pose("eve","wag_finger_left",a+w[1]-2,beat="eve_wags_finger")]},
  {"action":"release","id":"adam_on_mouse_again"},
  face("adam","dismay","front"),
  {"action":"parallel","id":"s02.b11d.take","frames":22,"do":[
   tic("adam","nod",0,4,beat="adam_takes_it"),
   {"action":"cross_arms","who":"eve","view":"side","stay":True,"frames_reach":5,"frames_hold":2,"at":4},
   beat("hold_on_adam",8,14)]}]}}
staged.update(scene2_end())
# ── scene 3 (tools/scene3_cues.py) ───────────────────────────────────────
sys.path.insert(0,str(HERE))
import scene3_cues, script_tools
X.update(scene3_cues.targets())
TEXT={k:v["text"] for k,v in script_tools.parse(HERE.parents[1]/"script.fountain")["lines"].items()}
staged.update(scene3_cues.cues(dict(say=say,move=move,click=click,face=face,pose=pose,tic=tic,point=point,hand=hand,drop=drop,beat=beat,key=key,S=S,L=L,TEXT=TEXT)))
# ── scene 4 (tools/scene4_cues.py) ───────────────────────────────────────
import scene4_cues
X.update(scene4_cues.TARGETS_X)
staged.update(scene4_cues.cues(dict(say=say,move=move,click=click,face=face,pose=pose,tic=tic,point=point,hand=hand,drop=drop,beat=beat,key=key,typing=typing,shot=shot,S=S,L=L,TEXT=TEXT)))
# ── the cuts between the room and the game (Draft 10) ────────────────────
# (block, frame in the block, the frame cut to).  Scene 1 ends on the
# push-in (s01.b05a); scene 2 opens on the game (its setup's marker);
# scene 4's dissolve is in its own cue.
CUTS=[("s02.b01.look",0,"board"),
      ("s02.b07.inspect",29,"room"),      # the rejection has registered: BACK TO THE ROOM, hold on Adam
      ("s02.b08.forget",8,"board"),       # he has the mouse again: the game fills the frame again
      ("s02.b11.reached",75,"room"),      # the replay is over: BACK TO THE ROOM
      ("s03.b01.setup",8,"board"),        # he has taken the mouse: the game fills the frame
      ("s03.b09.reached",67,"room"),      # the reveal is built: BACK TO THE ROOM
      ("s03.b10.compare",30,"board"),     # the click on Compare, in the room; the table fills the frame
      ("s03.b15.reveal",59,"room")]       # Eve's reveal is built: BACK TO THE ROOM
for bid,at,kind in CUTS:
    hits=[b for c in staged.values() for b in c["steps"] if b.get("id")==bid]
    if len(hits)!=1: sys.exit(f"no block {bid} for a cut")
    if hits[0].get("frames") is not None and at>=hits[0]["frames"]: sys.exit(f"{bid}: a cut on frame {at} is past the block's end")
    hits[0]["do"].append(shot(kind,at))
base["scenes"]["scene2"]["before"]=[dict(st,_subscene_marker="scene2_board",_shot_meta=SHOT_META["board"]) if "_subscene_marker" in st else st
                                    for st in base["scenes"]["scene2"]["before"]]
# Scene 3 opens with Adam's hand off the mouse, where scene 2 left it: he
# takes the mouse in s03.b01.
base["scenes"]["scene3"]["before"]=[st for st in base["scenes"]["scene3"]["before"] if st.get("id")!="adam_on_mouse"]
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
 "Choreography for the Pebble Trouble film, keyed by the beat notes of ../../script.fountain (Draft 10).  scene1 to scene4 are the script's four scene headings.",
 "Every beat is staged: scene 1 (s01.b01 to s01.b05a), scene 2 (s02.b01 to s02.b11d), scene 3 (s03.b01 to s03.b15d) and scene 4 (s04.b01 to s04.b04).",
 "The frame (Draft 10): the film opens in the room and pushes in on the monitor at the end of scene 1 (s01.b05a, two seconds) until the game fills the frame.  It cuts back to the room only where the script says BACK TO THE ROOM, and to the game again where it says the game fills the frame.  Each change is a camera marker in a timed block whose beat is shot.board or shot.room (CUTS in tools/build_cues.py; scene 4's dissolve is in its own cue).  In the render the game's frame is the blank monitor, framed edge to edge: the footage takes the whole frame there.",
 "Lines with no beat note of their own are not cued: each is the say step PAM compiles from its [[line: ...]] note and line_audio.json, as long as its recorded clip, and a cue holds a pose, a pointing arm or a hand on a hand through the lines that follow it.  A line with a beat note of its own is spoken by its cue, with a say step that names the line, so that the acting and the words share frames.",
 "The game is not drawn here.  Step beats name what the footage must match: mouse.move.<target> on a move of the mouse (.partial: it stops short), mouse.click.<target> on a click, mouse.stop.begin and mouse.stop.end round Adam's hesitation before Compute, mouse.down.<target> and mouse.up.<target> round a drag, mouse.scroll.<target> while the wheel rolls, key.<key>.<target> on a key typed into a target, screen.<event> where the screen must show something, and shot.<frame> where the frame changes.  make_timing.py turns them into the mouse choreography files shared with the footage.  So that it can, a staged cue is made of steps that take no time (release, attach_face) and timed blocks, and every beat is on a step written directly in a block.",
 "Faces: attach_face steps written with series/make_cast.py's attach_face(), so the head size is the design's."],
 "scenes":base["scenes"],"cues":cues}
json.dump(out,open(HERE.parent/'cues'/'animation_cues.json','w'),indent=1,ensure_ascii=False)
