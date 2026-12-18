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
X={"setup_board":-1.80,"setup_show":-1.77,"setup_seed":-1.74,"setup_new_game":-1.70,"rest":-1.85,"library_a":-1.78,"library_b":-1.73,"stopped":-1.665,"button_compute":-1.60,"button_inspect":-1.52}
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
cues=dict(base["cues"]); cues.update(staged)
# keep script order
order=json.load(open(HERE/'order.json'))
cues={k:cues[k] for k in order}
# after rejection the mouse hand is free: scene 2's later beats still expect it; put it back in s02.b08 placeholder
out={"cue_format":1,"_about":[
 "Choreography for the Pebble Trouble film, keyed by the beat notes of ../../script.fountain (Draft 8).  scene1 to scene4 are the script's four scene headings.",
 "Staged so far: s02.b01 to s02.b07c (twenty-one beats).  Every other beat has a PLACEHOLDER cue that holds the picture for a second, so that the project compiles with every line voiced and the staged beats can be watched in place.",
 "Most lines of dialogue are not cued: each is the say step PAM compiles from its [[line: ...]] note and line_audio.json, as long as its recorded clip, and a cue holds a pose, a pointing arm or a hand on a hand through the lines that follow it.  Thirteen lines have a beat note of their own (s02.b02a to s02.b02g, s02.b03a, s02.b04c, s02.b04b, s02.b07a, s02.b07b, s02.b07c): their cues speak them with a say step that names the line, so the acting and the words share frames.",
 "The game is not drawn here.  Step beats name what the game footage must match: mouse.move.<target> on a move of the mouse (.partial: it stops short), mouse.click.<target> on a click, mouse.stop.begin and mouse.stop.end round Adam's hesitation before Compute, key.<key>.<target> on a key typed into a target, and screen.<event> where the screen must show something (copies_arrive, c1_appears, rejected).  make_timing.py turns them into ../mouse-choreography.json, the file shared with the game footage.  So that it can, a staged cue is made of steps that take no time (release, attach_face) and timed blocks, and every beat is on a step written directly in a block.",
 "Faces: attach_face steps written with series/make_cast.py's attach_face(), so the head size is the design's."],
 "scenes":base["scenes"],"cues":cues}
json.dump(out,open(HERE.parent/'cues'/'animation_cues.json','w'),indent=1,ensure_ascii=False)
