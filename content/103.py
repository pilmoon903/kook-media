# kook 103 · 얼굴이 두껍다  (shown as post_no 012)
# sources (full notes: ops/facts/103.md; all seen as search summaries only, pages not opened):
#          Korea Herald (article/10800960): meaning, and that it differs from being insensitive to criticism (thick-skinned);
#          Konkuk Univ. Korean course page (sportsms.konkuk.ac.kr/bbs/kli-eng/4263/1141602/artclView.do): shameless, impudent, negative tone;
#          Merriam-Webster + Oxford Learner's 'thick-skinned': the English word is about criticism, not shame;
#          ctext.org/book-of-poetry/qiao-yan: a "thick face" line in the Book of Songs. No proven link to the Korean phrase.
#          NIKL '고사 성어를 찾아서' (korean.go.kr/nkview/nknews/200204/45_5.html; search summary only): meaning of 얼굴에 철판을 깔다.
#          "Just as harsh about other people" = our language judgment.
#          Who-can-say-it ratings = our language judgment. Example sentences are our own. Origin not found.
R=lambda t,s=26:f'<span class=rom style="font-size:{s}px">[{t}]</span>'
D=dict(
 ko='얼굴이 두껍다', ko_html='얼굴이 두껍다', title_px=128, ex_px=44, rom='eol-gu-ri du-kkeop-da', lit_px=80,
 lit_cover='"Your face is <span class=hl>thick.</span>"',
 words=[('얼굴','eol-gul','face'),('이','i','(particle)'),('두껍다','du-kkeop-da','to be thick')],
 lit2_px=108, lit_big='"Your face<br>is thick."',
 lit_cap='"Your face is thick."',
 lit_joke='Embarrassment knocks.<br>Nobody\'s <span class=hl style="font-weight:800">home</span>.',
 meaning='"You\'re<br><span class=hl>shameless.</span>"',
 bullets=['🍟 "I\'m not hungry." Ate all your fries','💸 Still owes you. Asked for more','👕 Borrowed your shirt. Sold it online'],
 vibe='Zero embarrassment.<br>Everyone else feels it for them.',
 use=[('01 · THE FRIEND WHO BORROWS AGAIN','또 빌려 달라고? 너 진짜 얼굴 두껍다.','tto bil-lyeo dal-la-go?<br>neo jin-jja eol-gul du-kkeop-da','"You want to borrow more? Have you no&nbsp;shame?"'),
      ('02 · ABOUT YOURSELF','나 얼굴 두꺼워서 이런 거 잘 물어봐.','na eol-gul du-kkeo-wo-seo<br>i-reon geo jal mu-reo-bwa','"I have no shame, so I\'m good at asking this&nbsp;stuff."')],
 ctx_title='How Koreans use it',ctx='It is a criticism, so save it for close friends who are laughing too. About yourself it usually works as a joke, just not mid-apology. In speech, 이 [i] is often dropped.',
 dont=[('✕ TO YOUR BOSS','팀장님은 얼굴이 두꺼우시네요.','tim-jang-ni-meun eol-gu-ri du-kkeo-u-si-ne-yo','Your boss took credit for your work?','true or not, you just called them shameless. Politely.'),
       ('✕ TO MEAN "THICK-SKINNED"','악플에도 안 흔들리네. 너 얼굴 두껍다!','ak-peu-re-do an heun-deul-li-ne.<br>neo eol-gul du-kkeop-da','Praising a friend who shrugs off mean comments?','they hear "shameless," not "tough." Say:<br><b class=ko>너 멘탈 강하다</b> '+R('neo men-tal gang-ha-da'))],
 safe={'Older':('no','A rude accusation'),'Same':('mid','Only if you\'re&nbsp;close'),'Younger':('mid','<span style="font-size:.8em">Sounds like a&nbsp;scolding</span>'),'Anyone':('ok','Any gender'),
       'Family':('mid','<span style="font-size:.8em">Siblings, not&nbsp;parents</span>'),'Friends':('ok','Close and&nbsp;laughing'),'Boss':('no','<span style="font-size:.8em">Attacks their&nbsp;character</span>'),'Stranger':('no','Sounds like a&nbsp;fight')},
 origin=dict(era='AN OLD IMAGE',title='Thick faces are not&nbsp;new.',
   body='Where the Korean phrase began is unclear. But the picture is old: the <b>Book of Songs</b>, a classic collection of Chinese poetry, already has a line about a thick face with no&nbsp;shame.',
   box_t='SAME IDEA, HARDER MATERIAL',box=f'<b class=ko>얼굴에 철판을 깔다</b> {R("eol-gu-re cheol-pa-neul kkal-da",24)}, "to lay an iron plate on your face": acting as if you feel no shame at all. Just as harsh about other&nbsp;people.',note='* Origin unclear. No proven link between the old poem and the Korean phrase.'),
 cta='Send this to the friend who <span class=hl>forgot their wallet</span> again.', cta_px=88, short='Shameless',
 stamp='NO SHAME', stamp_top=480,
 caption='''What does 얼굴이 두껍다 mean in Korean? 😏 Korean slang explained

Literally "your face is thick." Embarrassment can't get in.
Koreans say it about someone who should feel ashamed and doesn't.

또 빌려 달라고? 너 진짜 얼굴 두껍다.
[tto bil-lyeo dal-la-go? neo jin-jja eol-gul du-kkeop-da]
= You want to borrow more? Have you no shame?

What's the most shameless favor anyone ever asked you for? 👇
📩 Send this to the friend who wasn't hungry until your fries came.

#learnkorean #koreanslang #koreanphrases #koreanidioms #kdrama''',
 # short version, target 30-36 s
 reel=[
  [("Your face is thick?","Your face is&nbsp;thick?"),
   ("Uhl-goo-ree doo-kup-dah.","eolguri dukkeopda.")],
  [("Uhl-gool, face. Doo-kup-dah, thick.","Eolgul = face. Dukkeopda = thick."),
   ("Embarrassment knocks. Nobody's home.","Embarrassment knocks. Nobody's home.")],
  [("It means, you're shameless.","It means: <span\tstyle=font-size:.88em>you're&nbsp;shameless.</span>"),
   ("Not hungry. Ate your fries.","Not hungry. Ate&nbsp;your&nbsp;fries.")],
  [("Friend borrowing again? Tease them.","Friend <span\tstyle=font-size:.88em>borrowing&nbsp;again?</span> Tease&nbsp;them."),
   ("Or joke about yourself.","Or joke about&nbsp;yourself.")],
  [("Not the same as thick-skinned.","Not&nbsp;the&nbsp;same&nbsp;as \"thick\u2011skinned.\""),
   ("That's tough. This is shameless.","That's tough. This is shameless.")],
  [("Close friends? Fine.","Close friends? Fine."),
   ("Bosses or strangers? Never.","Bosses or&nbsp;strangers? Never.")],
  [("Where it began is unclear.","Where it began is unclear."),
   ("An old poem says it too.","An old poem says&nbsp;it&nbsp;too.")],
  [("Send this to the friend who forgot their wallet again.","Send this to the friend who&nbsp;forgot&nbsp;their wallet again."),
   ("Follow for more Korean. Netflix won't teach you.","Follow for more Korean. Netflix won't teach you.")],
 ],
 reel_caption='''Korean slang: 얼굴이 두껍다 = "your face is thick" 😏 What it really means

Careful: it's not "thick-skinned." That one can be a compliment. This one means you have no shame.

나 얼굴 두꺼워서 이런 거 잘 물어봐.
[na eol-gul du-kkeo-wo-seo i-reon geo jal mu-reo-bwa]
= I have no shame, so I'm good at asking this stuff.

When did having no shame actually work out for you? 👇
📩 Send this to the friend who asks for a discount everywhere.

#learnkorean #koreanslang #koreanphrases #koreanidioms #koreanculture''',
 hero=['😐 ❓','🚪 🤷','🍟 😋','💸 😏','🛡️ 🙅','✅ ❌','📜 😐','💌 👛'],
 char=dict(body=[0.52,0.48,0.78], stem=[0.28,0.52,0.25], speckle=False),
)
