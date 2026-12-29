# kook 101 · 귀가 얇다
# sources (full notes: ops/facts/101.md; all seen as search summaries only, pages not opened):
#          brunch.co.kr/@hwabregas/704: meaning, "easily accepts what others say" (its paper-in-the-wind image is an interpretation, not an origin);
#          Korea Herald (article/10824591): easily persuaded, mostly negative nuance; yugacrew.com yugawiki '팔랑귀': 팔랑귀 = a person with thin ears;
#          국립국어원 (korean.go.kr/nkview/nknews/200310/63_7.html): ㄼ pronunciation, 얇다 = [얄따].
#          귀가 밝다 = general language knowledge, not searched separately. Example sentences are our own. Origin not found.
R=lambda t,s=26:f'<span class=rom style="font-size:{s}px">[{t}]</span>'
D=dict(
 ko='귀가 얇다', ko_html='귀가 얇다', title_px=146, rom='gwi-ga yal-da', lit_px=80,
 lit_cover='"Your ears are <span class=hl>thin.</span>"',
 words=[('귀','gwi','ear'),('가','ga','(subject marker)'),('얇다','yal-da','to be thin')],
 lit2_px=108, lit_big='"Your ears<br>are thin."',
 lit_cap='"Your ears are thin."',
 lit_joke='Your earlobes are fine.<br>One "trust me" and you\'re <span class=hl style="font-weight:800">sold</span>.',
 meaning='"You\'re so<br>easily <span class=hl>swayed.</span>"',
 bullets=['🛒 One five-star review. Added to cart.','👕 "It looks great on you." Bought two.','🍣 Wanted pizza, heard "sushi," got sushi'],
 vibe='Not always fooled.<br>Just very easy to talk into things.',
 use=[('01 · YOU BOUGHT IT AGAIN','나 귀가 너무 얇아.','na gwi-ga neo-mu yal-ba','"I\'m way too easily talked into things."'),
      ('02 · TEASING A CLOSE FRIEND','너 진짜 귀 얇다.','neo jin-jja gwi yal-da','"You\'re so easily swayed."')],
 ctx_title='How Koreans use it',ctx='It points out a weakness, so it is never a compliment. Safest about yourself, playful with close friends, harsh with anyone else.',
 dont=[('✕ TO YOUR BOSS','부장님은 귀가 얇으시네요.','bu-jang-ni-meun gwi-ga yal-beu-si-ne-yo','Your boss changed the plan after one meeting?','you just questioned their judgment.<br>Save it for yourself:<br><b class=ko>제가 귀가 얇아서요</b> '+R('je-ga gwi-ga yal-ba-seo-yo')),
       ('✕ AFTER A SCAM','귀가 얇아서 당한 거야.','gwi-ga yal-ba-seo dang-han geo-ya','Your friend just lost money to a scammer?','it blames your friend instead of the scammer.')],
 safe={'Older':('no','Sounds like a&nbsp;judgment'),'Same':('mid','Close friends&nbsp;only'),'Younger':('mid','Can sound like a&nbsp;lecture'),'Anyone':('ok','Any gender'),
       'Family':('mid','Siblings, not&nbsp;parents'),'Friends':('ok','Friendly teasing'),'Boss':('no','Insults their&nbsp;judgment'),'Stranger':('no','Too personal')},
 origin=dict(era='FAMILY TREE',title='Origin: unknown.<br>Relatives: fun.',
   body=f'We found no reliable record of where it began. But meet its playful cousin:<br><b class=ko>팔랑귀</b> {R("pal-lang-gwi",24)}, a noun for a person with thin&nbsp;ears.',
   box_t='DON\'T MIX THEM UP',box=f'<b class=ko>귀가 밝다</b> {R("gwi-ga bak-da",24)}, "bright ears," is about sharp hearing, or catching news fast.',note='* Origin unclear. When the phrase first appeared is not known.'),
 cta='<span style="display:block;font-size:.85em">Send this to the<br>friend who gets<br><span class=hl>talked into</span> everything.</span>', cta_px=88, short='Easily swayed',
 stamp='SOLD!', stamp_top=480,
 caption='''What does 귀가 얇다 mean in Korean? 👂 Korean slang explained

Literally "your ears are thin." Your earlobes are fine.
Koreans say it about someone who is easily swayed by what others say.

너 진짜 귀 얇다.
[neo jin-jja gwi yal-da]
= You're so easily swayed.

What did someone talk you into lately? 👇
📩 Send this to the friend who changes their order after hearing yours.

#learnkorean #koreanslang #koreanphrases #koreanidioms #kdrama''',
 reel=[
  [("Your ears are thin?","Your ears are thin?"),
   ("Gwee-gah yahl-dah.","gwiga yalda.")],
  [("Gwee, ear. Yahl-dah, thin.","Gwi = ear. Yalda = thin."),
   ("Your earlobes are fine.","Your earlobes are fine.")],
  [("It means, you're easily swayed.","It means: you're easily swayed."),
   ("One good review? Sold.","One good review? Sold.")],
  [("Bought it again? Thin ears.","Bought it again? Thin ears."),
   ("Or tease a close friend.","Or tease a close friend.")],
  [("Your boss? That's an insult.","Your boss? That's an insult."),
   ("A scam victim? Just cruel.","A scam victim? Just cruel.")],
  [("About yourself? Pretty safe.","About yourself? Pretty safe."),
   ("Elders or strangers? No.","Elders or strangers? No.")],
  [("Origin? Unknown. Nickname? Pahl-lahng-gwee.","Origin? Unknown. Nickname? Pallanggwi."),
   ("Bright ears? Sharp hearing.","Bright ears? Sharp hearing.")],
  [("Send this to the friend who gets talked into everything.","Send this to the friend who gets talked into everything."),
   ("Follow for more Korean. Netflix won't teach you.","Follow for more Korean. Netflix won't teach you.")],
 ],
 reel_caption='''Korean slang: 귀가 얇다 = "your ears are thin" 👂 What it really means

A friend said "trust me." Now you own a second air fryer.

나 귀가 너무 얇아.
[na gwi-ga neo-mu yal-ba]
= I'm way too easily talked into things.

What's the last thing you bought because someone said "trust me"? 👇
📩 Send this to the friend who believes every five-star review.

#learnkorean #koreanslang #koreanphrases #koreanidioms #kpop''',
 hero=['👂 ❓','👂 📏','⭐ 🛒 💸','🛍️ 😅','👔 🙅','✅ ❌','👂 ✨','💌 👂'],
 ex_px=50,
 char=dict(body=[0.98,0.68,0.50], stem=[0.30,0.55,0.25], speckle=False),
)
