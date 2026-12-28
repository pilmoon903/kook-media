# kook 005 · 간이 배 밖으로 나왔다  (original order; shown as post_no 008)
# sources: 경향신문 2014-11-18 (khan.co.kr/article/201411181433505): 간이 크다 = drive and decisiveness, 간이 부었다 = reckless beyond courage,
#          간이 배 밖으로 나왔다 = so swollen the belly can't hold it; Pressian 2022-10-14 (articles/2022101419315638760): same three, "excessive bravado";
#          Korea Herald (article/3439635): extreme recklessness; liver's weight in traditional medicine "may be why". First use not found.
R=lambda t,s=26:f'<span class=rom style="font-size:{s}px">[{t}]</span>'
D=dict(
 ko='간이 배 밖으로 나왔다', ko_html='간이 배 밖으로<br>나왔다', title_px=122, rom='ga-ni bae ba-kkeu-ro na-wat-da', lit_px=62,
 lit_cover='"Your liver came<br>out of your <span class=hl>belly.</span>"',
 words=[('간이','ga-ni','liver'),('배','bae','belly'),('밖으로','ba-kkeu-ro','to the outside'),('나왔다','na-wat-da','came out')],
 lit2_px=88, lit_big='"Your liver came<br>out of your belly."',
 lit_cap='"Your liver came out of your belly."', cap_px=50, cap_bottom=600, photo_pos='20% 50%', ex_px=46, wb_px=50,  # photo_pos/cap_bottom keep the jumper visible
 lit_joke='No surgeon needed.<br>You just got <span class=hl style="font-weight:800">way too brave</span>.',
 meaning='"You\'ve got<br>some <span class=hl>nerve.</span>"',
 bullets=['😴 Skipped work, posted beach photos','💳 "Borrowed" mom\'s credit card','🥱 Yawned while the boss was talking'],
 vibe='Fearless, but not in a good way.<br>Half shock, half respect.',
 use=[('01 · A FRIEND SKIPS WORK','무단결근? 간이 배 밖으로 나왔네.','mu-dan-gyeol-geun? ga-ni bae ba-kkeu-ro na-wan-ne','"You skipped work without telling anyone? You\'ve got some nerve."'),
      ('02 · MOM\'S CREDIT CARD','엄마 카드로? 간이 배 밖으로 나왔구나.','eom-ma ka-deu-ro? ga-ni bae ba-kkeu-ro na-wat-gu-na','"With mom\'s card? Are you out of your mind?"')],
 ctx_title='How Koreans use it',ctx='Said when someone does something reckless. Funny between friends, a real scolding from a parent.',
 dont=[('✕ TO YOUR BOSS','부장님, 간이 배 밖으로 나오셨네요.','bu-jang-nim, ga-ni bae ba-kkeu-ro na-o-syeon-ne-yo','Your boss made a risky call?','you just called them reckless. Now it\'s your liver that\'s out.'),
       ('✕ AS PRAISE FOR A HERO','소방관님, 간이 배 밖으로 나왔네요!','so-bang-gwan-nim, ga-ni bae ba-kkeu-ro na-wan-ne-yo','Thanking a brave firefighter?','it means reckless, not brave. Say: <b class=ko>용감하시네요</b> '+R('yong-gam-ha-si-ne-yo'))],
 safe={'Older':('no','Very rude'),'Same':('ok','Close friends'),'Younger':('mid','Sounds like a scolding'),'Anyone':('ok','Any gender'),
       'Family':('mid','Siblings, not parents'),'Friends':('ok','Best fit'),'Boss':('no','Never'),'Stranger':('no','Starts a fight')},
 origin=dict(era='BODY LANGUAGE',title='First big. Then swollen. Then out.',
   body=f'In Korean, boldness lives in the liver. <b class=ko>간이 크다</b> {R("ga-ni keu-da",24)}, "big liver," is daring. <b class=ko>간이 부었다</b> {R("ga-ni bu-eot-da",24)}, "swollen liver," is too daring. Next stop: it no longer fits in your belly.',
   box_t='WHY THE LIVER?',box='It is one of the key organs in traditional Korean medicine, which may be why it turns up in so many sayings.',note='* Exact origin unclear. When the phrase first appeared is not known.'),
 cta='Send this to the friend with <span class=hl>no fear</span>.', cta_px=92, short='You\'ve got some nerve',
 stamp='NO FEAR', stamp_top=208,
 caption='''What does 간이 배 밖으로 나왔다 mean in Korean? 😱 Korean slang explained

Literally "your liver came out of your belly." No surgeon needed.
Koreans say it when someone gets way too bold.

무단결근? 간이 배 밖으로 나왔네.
[mu-dan-gyeol-geun? ga-ni bae ba-kkeu-ro na-wan-ne]
= You skipped work without telling anyone? You've got some nerve.

What's the boldest thing you ever got away with? 👇
📩 Send this to the friend who fears nothing.

#learnkorean #koreanslang #koreanphrases #koreanidioms #kdrama

Photo: Ellywa / Wikimedia Commons (CC BY-SA 3.0)''',
 # week 2 length test (RUNBOOK): short 30-40 s version
 reel=[
  [("Your liver came out?","Your liver came out?"),
   ("Gah-nee beh bah-kuh-ro nah-waht-dah.","gani bae bakkeuro nawatda.")],
  [("Liver, belly, outside, came out.","Liver. Belly. Outside. Came out."),
   ("No surgeon needed.","No surgeon needed.")],
  [("It means, you've got some nerve.","It means: you've got some nerve."),
   ("Fearless, but not in a good way.","Fearless, but not in a good way.")],
  [("Your friend skipped work? Say it.","Your friend skipped work? Say it."),
   ("They used mom's credit card? Definitely say it.","They used mom's credit card? Definitely say it.")],
  [("Never to your boss.","Never to your boss."),
   ("And it's not praise. It means reckless, not brave.","And it's not praise. It means reckless, not brave.")],
  [("Close friends? Yes.","Close friends? Yes."),
   ("Elders or strangers? No.","Elders or strangers? No.")],
  [("In Korean, a big liver means you're daring.","In Korean, a big liver means you're daring."),
   ("Too daring? It swells, until it doesn't fit.","Too daring? It swells, until it doesn't fit.")],
  [("Send this to the friend who fears nothing.","Send this to the friend who fears nothing."),
   ("Follow for more Korean. Netflix won't teach you.","Follow for more Korean. Netflix won't teach you.")],
 ],
 reel_caption='''Korean slang: 간이 배 밖으로 나왔다 = "your liver came out of your belly" 😱 What it really means

Medically fine. Socially in danger. It's for someone who got way too bold.

엄마 카드로? 간이 배 밖으로 나왔구나.
[eom-ma ka-deu-ro? ga-ni bae ba-kkeu-ro na-wat-gu-na]
= With mom's card? Are you out of your mind?

Who in your group has the biggest liver? 👇
📩 Send this to the friend who replies "k" to their boss.

#learnkorean #koreanslang #koreanphrases #koreanidioms #kpop''',
 hero=['😱 ❗','🏥 🙅','😎 🔥','🏖️ 💳','👔 🙅','✅ ❌','😤 🎈 💥','💌 😎'],
 char=dict(body=[0.62,0.20,0.16], stem=[0.25,0.50,0.22], speckle=False),
)
