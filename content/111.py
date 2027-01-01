# kook 111 · 입이 귀에 걸리다  (shown as post_no 012)
# sources (full notes: ops/facts/111.md; ALL seen as search summaries only, no page was opened and read):
#   meaning (so happy that you smile very widely): usage in news headlines and interviews, xportsnews.com/article/1504068 and /1219490 (said about oneself),
#          spotvnews.co.kr idxno=527505 (the form 걸렸네), starnewskorea.com 2025102722053662642 (happy after a win);
#          v.daum.net/v/20250208181440888 and brunch.co.kr/@loiskim01/320: matched with English "smile from ear to ear".
#          A dictionary entry was NOT confirmed, so nothing on screen says "dictionary".
#   English "grin from ear to ear" = smile very widely: merriam-webster.com (grin from ear to ear), oxfordlearnersdictionaries.com (grin).
#   함박웃음 = a big, bright smile: kaikki.org (Wiktionary data) 함박웃음. OK toward anyone (our judgment of tone, no source).
#   기분 좋아 보이세요 = plain polite Korean, our own suggestion. Who-to-say-it-to ratings are also our judgment of tone.
#   Origin: no first use or record found. "English stretches it, Korean hangs it up" compares the two literal pictures; it is not an origin.
#   Romanization follows standard pronunciation rules (걸렸네 [걸련네] = geol-lyeon-ne). Example sentences are our own.
R=lambda t,s=26:f'<span class=rom style="font-size:{s}px">[{t}]</span>'
D=dict(
 ko='입이 귀에 걸리다', ko_html='입이 귀에<br>걸리다', title_px=128, ex_px=46, rom='i-bi gwi-e geol-li-da', lit_px=64,
 lit_cover='"Your mouth is hanging<br>on your <span class=hl>ears.</span>"',
 words=[('입이','i-bi','mouth'),('귀에','gwi-e','on the ears'),('걸리다','geol-li-da','to be hung')],
 lit2_px=84, lit_big='"Your mouth is<br>hanging on your&nbsp;ears."',
 lit_cap='"Your mouth is hanging on your ears."',
 lit_joke='Your smile ran out of face.<br>It had to <span class=hl style="font-weight:800">park on your ears</span>.',
 meaning='"You\'re grinning<br>from ear to <span class=hl>ear.</span>"',
 bullets=['🎁 The gift was exactly what you wanted.','🍗 They saved you the last drumstick.','🐶 The puppy picked your lap.'],
 vibe='Pure happiness, zero poker face.<br>Everyone can tell.',
 use=[('01 · A FRIEND IS GLOWING','너 입이 귀에 걸렸네! 선물 받았어?','neo i-bi gwi-e geol-lyeon-ne!<br>seon-mul ba-da-sseo?','"You\'re grinning from ear to ear! Did you get a present?"'),
      ('02 · YOUR OWN GOOD DAY','나 너무 좋아서 입이 귀에 걸렸어.','na neo-mu jo-a-seo i-bi gwi-e geol-lyeo-sseo','"I\'m so happy, I\'m grinning from ear to ear."')],
 ctx_title='How Koreans use it',ctx='Warm, with a light tease: your joy is all over your face. Saying it about yourself? Fine with almost anyone. Polite form: <b class=ko>걸렸어요</b> '+R('geol-lyeo-sseo-yo',24),
 dont=[('A BIT AWKWARD · SERIOUS BOSS','부장님, 입이 귀에 걸리셨네요.','bu-jang-nim, i-bi gwi-e geol-li-syeon-ne-yo','Your very serious boss is beaming?','it\'s polite, but still a little tease. Fine if you\'re close. If not, try "You look happy":<br><b class=ko>기분 좋아 보이세요</b> '+R('gi-bun jo-a bo-i-se-yo')),
       ('TOO BIG · A SMALL POLITE SMILE','와, 입이 귀에 걸렸네!','wa, i-bi gwi-e geol-lyeon-ne','Someone gave you a tiny, polite smile?','not rude, just the wrong size. Save it for a full-face grin.')],
 safe={'Older':('mid','Fine if you\'re close'),'Same':('ok','Easy and friendly'),'Younger':('ok','Shares the joy'),'Anyone':('ok','Any gender'),
       'Family':('ok','Politely to elders'),'Friends':('ok','Best fit'),'Boss':('mid','Only if you\'re close'),'Stranger':('mid','Not rude, just&nbsp;sudden')},
 origin=dict(era='SAME GRIN, TWO LANGUAGES',title='English stretches it.<br>Korean hangs it&nbsp;up.',
   body='In English, a grin runs from ear to ear. In Korean, your mouth hangs on your ears like a coat on a hook. Where the Korean phrase began, we couldn\'t find out.',
   box_t='ONE MORE HAPPY WORD',box=f'<b class=ko>함박웃음</b> {R("ham-ba-gu-seum",24)}, "a big, bright smile." A sweet word for anyone\'s smile.',note='* Origin unclear. When the phrase first appeared is not known.'),
 cta='Send this to the<br>friend who <span class=hl>grins<br>at&nbsp;puppies</span>.', cta_px=92, short='Grinning from ear&nbsp;to&nbsp;ear',
 stamp='BIG GRIN', stamp_top=230,
 caption='''What does 입이 귀에 걸리다 mean in Korean? 😁 Korean slang explained

Literally "your mouth is hanging on your ears." Your smile simply ran out of face.
Koreans say it when someone is so happy they can't stop grinning.

너 입이 귀에 걸렸네! 선물 받았어?
[neo i-bi gwi-e geol-lyeon-ne! seon-mul ba-da-sseo?]
= You're grinning from ear to ear! Did you get a present?

What was the last thing that made you grin like this? 👇
📩 Send this to the friend who can't hide good news.

#learnkorean #koreanslang #koreanphrases #koreanidioms #kdrama''',
 # short version, target 30-36 s
 reel=[
  [("Your mouth's hanging on your ears?","Your mouth's hanging on your ears?"),
   ("Ee-bee gwee-eh gull-lee-dah.","ibi<br><wbr>gwie&nbsp;geollida.")],
  [("Mouth. Ears. Hanging.","Mouth. Ears.&nbsp;Hanging."),
   ("Your smile ran out of face.","Your smile ran out of face.")],
  [("It means, grinning ear to ear.","It means:&#8203;&#8203; grinning<br><wbr>ear&nbsp;to&nbsp;ear."),
   ("The puppy picked your lap.","The puppy<br><wbr>picked&nbsp;your&nbsp;lap.")],
  [("Friend got a present? Say it.","Friend got<br><wbr>a&nbsp;present? Say it."),
   ("About yourself? Works too.","About yourself? Works too.")],
  [("Your serious boss? Awkward.","Your<br><wbr>serious&nbsp;boss? Awkward."),
   ("Tiny polite smile? Too small.","Tiny<br><wbr>polite&nbsp;smile? Too small.")],
  [("Friends and family? Yes.","Friends<br><wbr>and&nbsp;family? Yes."),
   ("Strangers? Bit sudden.","Strangers?<br><wbr>Bit&nbsp;sudden.")],
  [("Origin? Not found.","Origin?<br><wbr>Not&nbsp;found."),
   ("Big bright smile? Hahm-bah-goo-soom.","Big<br><wbr>bright&nbsp;smile? Hambaguseum.")],
  [("Send this to the friend who grins at puppies.","Send this to the friend who grins at puppies."),
   ("Follow for more Korean. Netflix won't teach you.","Follow for more Korean. Netflix won't teach you.")],
 ],
 reel_caption='''Korean slang: 입이 귀에 걸리다 = "your mouth is hanging on your ears" 😁 What it really means

Someone saved you the last drumstick. Good luck getting that smile down.

나 너무 좋아서 입이 귀에 걸렸어.
[na neo-mu jo-a-seo i-bi gwi-e geol-lyeo-sseo]
= I'm so happy, I'm grinning from ear to ear.

What tiny thing made your whole day this week? 👇
📩 Send this to the friend who grins at every puppy.

#learnkorean #koreanslang #koreanphrases #koreanidioms #koreanlanguage''',
 hero=['😁 ❓','👄 🪝 👂','🐶 💛 😁','🎁 😆','👔 🙂','✅ 💛','😁 🌸','💌 🐶'],
 char=dict(body=[0.98,0.62,0.70], stem=[0.35,0.62,0.32], speckle=False),
)
