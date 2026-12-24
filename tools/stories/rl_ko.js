const RL = (() => {
  /* Read tab: short stories about 시시 built from hand-written frames with gaps. A gap takes a word of its kind
     unchanged (dictionary form), so every frame is written so that any member of the kind reads correctly there:
       nouns (food, drink, place, person, animal, thing, act, skill, time): a plain noun; its particle is its own token
       act: activity nouns that work with 을 하다 / 을 좋아하다; skill: things one is good at (을 잘하다 / 을 배우다)
       person: people one talks to in plain polite 해요 style, no honorific verbs
       happy, low, taste, look, cond, weather: adjectives, only as the last word of a plain-style sentence (a diary
         line, a note or a thought), right before . or ! (there the dictionary form is the right form)
       time: first in the sentence, followed by , ; frames with {time} are told in the past
     Tokens are separated by single spaces. A token starting with - is a particle joined to the word before it;
     two-shape particles are always written in their after-consonant shape (-은 -이 -을 -과 -으로 -이에요 ...) and
     the app picks the shape. Source form of a word: word meaning (the first space splits them). Checked by check_rl_ko.mjs */
  const L = {
    food: `밥 rice; a meal|빵 bread|라면 ramyeon (instant noodles)|김치 kimchi|떡 rice cake|김밥 gimbap (seaweed rice rolls)|떡볶이 tteokbokki (spicy rice cakes)|비빔밥 bibimbap (mixed rice)|불고기 bulgogi (marinated beef)|만두 dumplings|냉면 cold noodles|김치찌개 kimchi stew|된장찌개 soybean paste stew|삼계탕 ginseng chicken soup|갈비 galbi (grilled ribs)|삼겹살 grilled pork belly|국수 noodles|두부 tofu|계란 eggs|생선 fish|고기 meat|닭고기 chicken|감자 potatoes|고구마 sweet potatoes|옥수수 corn|사과 apples|딸기 strawberries|수박 watermelon|포도 grapes|귤 mandarin oranges|바나나 bananas|복숭아 peaches|참외 Korean melon|감 persimmons|과자 snacks; biscuits|사탕 sweets; candy|아이스크림 ice cream|호떡 hotteok (sweet filled pancake)|붕어빵 bungeoppang (fish-shaped bun)|팥빙수 patbingsu (shaved ice with red beans)|잡채 japchae (glass noodles)|칼국수 knife-cut noodle soup`,
    drink: `물 water|우유 milk|커피 coffee|녹차 green tea|홍차 black tea|보리차 barley tea|유자차 citron tea|생강차 ginger tea|콜라 cola|사이다 lemon-lime soda|코코아 hot chocolate|식혜 sikhye (sweet rice drink)|수정과 sujeonggwa (cinnamon punch)|두유 soy milk|음료수 a soft drink`,
    place: `학교 school|대학교 university|도서관 library|공원 park|놀이터 playground|시장 market|편의점 convenience store|백화점 department store|마트 supermarket|식당 restaurant|분식집 snack bar|빵집 bakery|꽃집 flower shop|서점 bookshop|영화관 cinema|박물관 museum|미술관 art gallery|동물원 zoo|놀이공원 amusement park|수영장 swimming pool|체육관 gym; sports hall|운동장 sports field|노래방 karaoke room (noraebang)|찜질방 jjimjilbang (Korean sauna)|공항 airport|기차역 train station|바다 the sea|해변 the beach|산 the mountains|강 the river|호수 the lake|한강 the Han River|남산 Namsan (a hill in Seoul)|경복궁 Gyeongbokgung Palace|서울 Seoul|제주도 Jeju Island|시골 the countryside`,
    person: `친구 friend|단짝 best friend|짝꿍 desk mate; best buddy|동생 younger brother or sister|남동생 younger brother|여동생 younger sister|사촌 cousin|이웃 neighbour|동료 colleague|후배 junior (at school or work)`,
    animal: `고양이 cat|개 dog|강아지 puppy|토끼 rabbit|곰 bear|호랑이 tiger|원숭이 monkey|코끼리 elephant|판다 panda|여우 fox|사슴 deer|기린 giraffe|양 sheep|염소 goat|소 cow|돼지 pig|닭 chicken (the bird)|오리 duck|병아리 chick|거북이 turtle|다람쥐 chipmunk|고슴도치 hedgehog|너구리 raccoon dog|수달 otter`,
    thing: `책 book|사전 dictionary|공책 notebook|수첩 pocket notebook|일기장 diary (the book)|소설 novel|잡지 magazine|만화책 comic book|동화책 storybook|연필 pencil|볼펜 ballpoint pen|지우개 eraser|필통 pencil case|우산 umbrella|모자 hat|양말 socks|장갑 gloves|목도리 scarf (knitted)|스카프 scarf (light)|지갑 wallet|시계 watch; clock|안경 glasses|거울 mirror|사진 photo|지도 map|인형 doll; soft toy|장난감 toy|공 ball|컵 cup; mug|부채 hand fan|수건 towel|손수건 handkerchief|반지 ring|목걸이 necklace|머리핀 hairpin|우표 stamp|엽서 postcard|달력 calendar|카메라 camera|휴대폰 mobile phone`,
    act: `수영 swimming|요리 cooking|운동 exercise|산책 a walk|쇼핑 shopping|청소 cleaning|빨래 laundry|설거지 the washing-up|공부 studying|숙제 homework|여행 travelling; a trip|낚시 fishing|등산 hiking|독서 reading|축구 football|농구 basketball|야구 baseball|탁구 table tennis|테니스 tennis|태권도 taekwondo`,
    skill: `수영 swimming|요리 cooking|운전 driving|피아노 piano|기타 guitar|영어 English|한국어 Korean (the language)|수학 maths|그림 drawing; painting|춤 dancing|노래 singing|축구 football|농구 basketball|탁구 table tennis|테니스 tennis|태권도 taekwondo|바둑 baduk (the board game Go)`,
    time: `오늘 today|어제 yesterday|그저께 the day before yesterday|지난주 last week|지난달 last month|작년 last year`,
    happy: `기쁘다 happy; glad|행복하다 happy|즐겁다 fun; enjoyable|좋다 good; nice|편안하다 peaceful; at ease|상쾌하다 refreshing; refreshed`,
    low: `슬프다 sad|피곤하다 tired|외롭다 lonely|심심하다 bored|우울하다 gloomy; down|힘들다 hard; worn out|속상하다 upset|아쉽다 a shame; disappointing`,
    taste: `맛있다 delicious|훌륭하다 excellent|특별하다 special|독특하다 unusual; one of a kind|완벽하다 perfect|놀랍다 amazing`,
    look: `귀엽다 cute|예쁘다 pretty|똑똑하다 clever|착하다 good-natured; kind|씩씩하다 brave and lively|멋있다 cool; handsome|아름답다 beautiful|용감하다 brave|조용하다 quiet|건강하다 healthy`,
    cond: `비싸다 expensive|싸다 cheap|예쁘다 pretty|귀엽다 cute|크다 big|작다 small|멋있다 stylish; cool|가볍다 light (not heavy)|튼튼하다 sturdy; strong|특이하다 unusual`,
    weather: `춥다 cold|덥다 hot|따뜻하다 warm|시원하다 cool; fresh|맑다 clear; sunny|흐리다 cloudy; grey|쌀쌀하다 chilly`,
    // the whole stories' own kinds
    dish: `김밥 gimbap (seaweed rice rolls)|떡볶이 tteokbokki (spicy rice cakes)|비빔밥 bibimbap (mixed rice)|불고기 bulgogi (marinated beef)|만두 dumplings|냉면 cold noodles|김치찌개 kimchi stew|삼겹살 grilled pork belly|국수 noodles|갈비 galbi (grilled ribs)|라면 ramyeon (instant noodles)|삼계탕 ginseng chicken soup`,
    fruit: `사과 apples|딸기 strawberries|수박 watermelon|포도 grapes|귤 mandarin oranges|바나나 bananas|복숭아 peaches`,
    gift: `책 book|모자 hat|장갑 gloves|목도리 scarf|시계 watch|컵 cup; mug|인형 doll; soft toy|우산 umbrella|양말 socks|수첩 pocket notebook`,
    carry: `모자 hat|우산 umbrella|수첩 pocket notebook|시계 watch|안경 glasses|지도 map|사전 dictionary|카메라 camera|손수건 handkerchief|목도리 scarf`,
    town: `서점 bookshop|공원 park|마트 supermarket|도서관 library|분식집 snack bar|영화관 cinema|박물관 museum|동물원 zoo|시장 market|편의점 convenience store`,
    pet: `강아지 puppy|고양이 cat|토끼 rabbit|병아리 chick|오리 duck`,
    hobby: `수영 swimming|요리 cooking|춤 dancing|노래 singing|그림 drawing; painting|탁구 table tennis|태권도 taekwondo`,
  };
  const cat = {}, gloss = {}, home = {}, base = {};
  const entry = x => { const i = x.indexOf(' '); return [x.slice(0, i), x.slice(i + 1)]; };
  for (const [k, v] of Object.entries(L)) cat[k] = v.split('|').map(x => { const [w, g] = entry(x.trim()); gloss[w] ||= g; return w; });
  cat.happy = cat.happy.filter(w => !['편안하다', '상쾌하다'].includes(w));   // said of a cake or a present
  // the fixed words in the frames, with what they mean there; an inflected verb or adjective names its dictionary form after =
  const G = `-은 (topic marker: as for …)|-이 (subject marker)|-을 (object marker)|-과 and; with|-으로 to; as; for; through (선물로: as a present; 처음으로: for the first time)|-이에요 is; am; are|-이었어요 was; were|-이라고 (marks what is said or thought)|-이라는 called; the … (word) “…”|-이나 as many as (surprise at a large amount)|-에 at; in; on; to|-에서 at; in (where something happens); from|-에게 to (a person or animal)|-도 also; too; even|-의 's; of|-만 only|-까지 as far as; until|-부터 from; since|-보다 than|-마다 every|그 that; the|후에 after (that)|이 this|두 two|한 one|번 time(s) (한 번도: not even once)|사람 person; people|시 o'clock|그릇 bowl(s)|가지 kinds (두 가지: two kinds)|입 a mouthful (한 입: a bite)|하나 one|우리 we; our|오늘 today|어제 yesterday|내일 tomorrow|아침 morning; breakfast|저녁 evening|밤 night|토요일 Saturday|일요일 Sunday|매일 every day|그날 that day|그때 just then; at that time|다음 next|날 day|주 week|일주일 a week|전 before|동안 while; during|때 when; time|하루 a day|시간 time; free time|처음 the first time; the beginning|첫날 the first day|아까 a while ago; earlier|이번 this time|이제 now|그래서 so; that is why|그리고 and; and then|하지만 but|그런데 but; however|정말 really; truly|아주 very|너무 too; so|참 really; so|많이 a lot|조금 a little|조금씩 little by little|더 more|제일 most; first of all (제일 먼저: first of all)|다 all; completely|같이 together|혼자 alone|다시 again|벌써 already|계속 kept (doing); all the time|먼저 first|바로 right away|금방 soon; in no time|점점 more and more|훨씬 much (more)|천천히 slowly|조용히 quietly|열심히 hard; with effort|갑자기 suddenly|잠깐 for a moment|모두 all; everyone|직접 oneself; by hand|잘 well|못 cannot|와=오다 come|시시 Shi Shi (the lion)|배 stomach; belly|집 home; house|방 room|침대 bed|밑 under; the bottom|밖 outside|안 not; inside|위 on top; the top|앞 front (앞으로: from now on)|속 inside (속으로: to oneself)|거기 there|창문 window|창밖 outside the window|자리 seat; spot|길 road; the way|가게 shop; restaurant|기차 train|비 rain|눈 eye; snow|바람 wind; breeze|날씨 weather|산 mountains|강 river|공원 park|시장 market|백화점 department store|머리 head|목 throat|손 hand; hands|마음 heart; feelings|잠 sleep|감기 a cold|모습 the sight (of someone); how someone looks|생각 thought; thinking (… 생각이 나다: keep thinking of …)|말 words; what someone said|이야기 talk; chat|소리 sound; voice|냄새 smell|모양 shape|가족 family|친구 friend|아이 child|선물 present|생일 birthday|공책 notebook|편지 letter|사진 photo|책 book|우산 umbrella|옷 clothes|꽃 flowers|노래 song; singing|요리 cooking|밥 rice; a meal|물 water|계란 eggs|죽 rice porridge|있었어요=있다 there was; was|있어요=있다 there is; is (배우고 있어요: is learning; 할 수 있어요: can)|있고=있다 there is … and|있기=있다 (먹을 수 있기 때문에: because you can eat)|없었어요=없다 there was no; did not have|없어서=없다 since there was no; since (he) had never|없었지만=없다 had never …, but|먹었어요=먹다 ate|먹고=먹다 eat and; ate and (먹고 싶다: want to eat)|먹어=먹다 eat (먹어 보다: try eating)|먹을=먹다 to eat (먹을 것: something to eat)|먹은=먹다 ate (먹은 거예요?: have eaten?)|싶었어요=싶다 wanted to|맛있었어요=맛있다 was delicious|갔어요=가다 went|가서=가다 went and|가=가다 go (가 보다: try going)|가는=가다 going (가는 길에: on the way)|샀어요=사다 bought|사=사다 buy (사 오다: buy and bring; 사 주다: buy for someone)|왔어요=오다 came; fell (rain, snow)|오는=오다 coming; falling (비 오는 날: a rainy day)|온=오다 (두고 온: had left behind)|전화했어요=전화하다 phoned|했어요=하다 did; said|할=하다 do (할 거예요: will do)|해=하다 do (해 보다: try doing)|하지=하다 (하지 않아서: because (he) did not do)|좋아해요=좋아하다 likes|좋아하는=좋아하다 likes (좋아하는 것 같다: seems to like)|기뻤어요=기쁘다 was happy|많았어요=많다 there were many; there was a lot|조용했어요=조용하다 was quiet|읽었어요=읽다 read|읽고=읽다 read and|일어나서=일어나다 stood up and|마셨어요=마시다 drank|마시고=마시다 drank and|타고=타다 riding; taking (a train)|부르면서=부르다 while singing|시켰어요=시키다 ordered (food)|걸렸어요=걸리다 caught (a cold)|가져왔어요=가져오다 brought|찍었어요=찍다 took (photos)|예뻤어요=예쁘다 was pretty|봤어요=보다 saw; looked at|보고=보다 saw and; looking at|보러=보다 to see|보면서=보다 while looking at|보니=보다 (해 보니: having tried it; 알고 보니: as it turned out)|보기로=보다 (decided) to try|본=보다 (… 본 적: ever having tried)|보였어요=보이다 could be seen|찾았어요=찾다 found|나갔어요=나가다 went out|만들기로=만들다 (decided) to make|만든=만들다 made (that someone made)|만들고=만들다 making (만들고 있었는데: were making)|만들=만들다 make (만들 수 있었어요: could make)|만들어=만들다 make (만들어 보다: try making)|웃었어요=웃다 laughed; smiled|웃으면서=웃다 laughing; with a smile|거예요 (-ㄹ 거예요) will|따뜻한=따뜻하다 warm|들었어요=들다 fell (잠이 들었어요: fell asleep)|들고=들다 holding; carrying|썼어요=쓰다 wrote|보냈어요=보내다 sent|만난=만나다 (오늘 만난: met today)|물어봤어요=물어보다 asked|가르쳐=가르치다 teach; show (가르쳐 주다: show someone)|줬어요=주다 gave; did for (him)|줄 give; how to (할 줄 알다), that (… 인 줄 알다)|주니까=주다 when (he) did (it) for|자고=자다 sleeping (자고 있었어요: was sleeping)|잤어요=자다 slept|씻고=씻다 washed and|넣었어요=넣다 put in|좋은=좋다 good|좋겠다=좋다 I hope (… 되면 좋겠다: I hope it will be)|좋았어요=좋다 was good|않았어요=않다 (… 지 않았어요: did not)|생각했어요=생각하다 thought|골랐어요=고르다 chose|배우고=배우다 learning (배우고 있어요: is learning)|못했어요=못하다 could not|알고=알다 (알고 보니: as it turned out)|작은=작다 small; little|놀러=놀다 to have fun (놀러 가다: go on an outing)|끓여=끓이다 cook (by boiling)|수 way; ability (-ㄹ 수 있다: can)|때문에 because|적 (-ㄴ 적이 있다) the experience of having (done)|것 thing; something|같았어요=같다 seemed|같은=같다 such as; like|알려=알리다 tell (알려 주다: tell someone)|시작했어요=시작하다 started|자기 his own; her own|났어요=나다 came up (생각이 났어요: kept thinking of)|적혀=적히다 written (적혀 있어요: is written)|적었어요=적다 wrote down|두고=두다 left (두고 오다: leave behind)|달려갔어요=달려가다 ran|내리고=내리다 falls (rain) and|올렸어요=올리다 put on top|부탁했어요=부탁하다 asked (him) to look after|있었지만=있다 had (done it) before, but|깜짝 with a start|금요일 Friday|호야 Hoya (the tiger)|쪽지 note|가까워요=가깝다 is near|배고파=배고프다 I'm hungry|빨리 quickly|가자=가다 let's go|바빠서=바쁘다 busy, so|점심 lunch|걸으면서=걷다 while walking|아무거나 anything at all|바구니 basket|이것 this|맛있겠다=맛있다 looks tasty|저것 that (over there)|사자=사다 let's buy|말했어요=말하다 said|돈 money|많지=많다 much, many|않아=않다 is not|있는=있다 that is (there)|코너 section (of a shop)|아주머니 the lady (middle-aged)|한번 once; try (…ing)|드셔 eat (polite)|보세요=보다 please try|또 again|쳐다보자=쳐다보다 when (she) stared|민망해서=민망하다 embarrassed, so|봉지 bag (counting)|문제 problem|생겼어요=생기다 came up|딱 just; exactly|남아=남다 left over|반값 half price|스티커 sticker|붙어=붙다 stuck on|옆 next to|할머니 grandma; old lady|계셨어요=계시다 was (polite)|생각하다가=생각하다 after thinking|가져가세요=가져가다 please take it|실망했어요=실망하다 was let down|그럼 then|어떡해 what will we do|다른 another; different|거 thing|만들면=만들다 if we make|돼=되다 that works|너 you|-하고 with; and|뭐든 anything|맛있어=맛있다 is tasty|기뻐하셨어요=기뻐하다 was delighted|손자 grandson|오는데=오다 is coming, and|좋아하거든=좋아하다 because (he) likes|고마워=고맙다 thank you|가방 bag|꺼내=꺼내다 taking out|주셨어요=주다 gave (polite)|계산하고=계산하다 after paying|나오니까=나오다 when they came out|뛰자=뛰다 let's run|뛰었지만=뛰다 ran, but|빨랐어요=빠르다 was faster|도착했을=도착하다 (when they) arrived|젖어=젖다 wet|돌아와서=돌아오다 after coming back|요리했어요=요리하다 cooked|소파 sofa|앉아=앉다 sitting|닮았어=닮다 looks like|작게 quietly; small|싶어=싶다 want to|묻자=묻다 when (he) asked|고개 head|끄덕이고=끄덕이다 nodding|전화 phone call|걸었어요=걸다 made (a call)|댁 house (polite)|멀어서=멀다 far, so|일 work; one|년 year|먹었니=먹다 did you eat?|물으셨어요=묻다 asked (polite)|네 yes; your; four|선물하고=선물하다 to give as a present|천 a thousand|원 won|-밖에 only (nothing but)|멋있었지만=멋있다 was stylish, but|비쌌어요=비싸다 was expensive|어떡하지 what do I do|물건 goods|쌌지만=싸다 was cheap, but|그래도 even so|만 ten thousand|넘었어요=넘다 was over|아저씨 the man (middle-aged)|누구 who|거니 is it that you…?|물었어요=묻다 asked|친한=친하다 close (friend)|웃으며=웃다 smiling|걸 the thing|줘=주다 give|엄마 mum|중요해=중요하다 is important|비싸지=비싸다 be expensive|않아도=않다 even if not|오래 for a long time|케이크 cake|설탕 sugar|첫 first|번째 (…th) time|이상했어요=이상하다 was strange|달았어요=달다 was sweet|세 three|드디어 at last|성공했어요=성공하다 succeeded|부엌 kitchen|온통 all over|천지 full of|돌아온=돌아오다 who came back|얼굴 face|크게 loudly; big|도와줄까=도와주다 shall I help?|아니 no|거야 I'm going to|축하해=축하하다 congratulations|그렸어요=그리다 drew|그려서=그리다 drew, so|-처럼 like|밤늦게까지 until late at night|자지=자다 sleep|아니야=아니다 it is not|너야 it's you|나눠=나누다 sharing|주고=주다 giving|큰=크다 big|조각 piece|오래된=오래되다 old|꺼냈어요=꺼내다 took out|나란히 side by side|둘 the two|크림 cream|범벅 smeared all over|이게 this (is)|파티야 is (our) party|먹었어=먹다 ate|주는=주다 who give|많지만=많다 are many, but|없어=없다 there is no|최고 the best|일어나니=일어나다 when (he) got up|받은=받다 received|소중한=소중하다 precious|책상 desk|찾아봤지만=찾아보다 looked for, but|문 door|뒤 behind; after|나온=나오다 that came out|건 the thing (is)|오래전 long ago|잃어버린=잃어버리다 lost|짝 one (of a pair); partner|앉아서=앉다 sitting down|갔고=가다 went, and|먹었고=먹다 ate, and|오후 afternoon|수아 Sua (a friend)|어디 where|있을까=있다 could it be|혹시 by any chance|여기 here|아니요 no|직원 staff member|열쇠 key|보여=보이다 showing|줬지만=주다 did, but|그다음 after that|경찰서 police station|경찰 police|뭔가 something|물고=물다 holding in its mouth|뛰어가던데=뛰어가다 ran off (I saw)|동네 the neighbourhood|돌아다니다가=돌아다니다 after going around|겨우 finally; barely|있던=있다 that was|낡은=낡다 worn out|신발 shoe|지치고=지치다 tired, and|속상했어요=속상하다 was upset|알면=알다 if (she) knows|슬퍼하실=슬퍼하다 will be sad|텐데 I'm sure…|있어=있다 is (there)|갔잖아=가다 you went, remember?|이야기하다가=이야기하다 while talking|그냥 just like that|부끄러웠어요=부끄럽다 was embarrassed|고마워서=고맙다 grateful, so|먹으면서=먹다 while eating|뭐 what|먹다가=먹다 while eating|왜 why|그렇게 so; like that|어렸을=어리다 (when I) was little|살았어=살다 lived|떠나는=떠나다 leaving|이걸 this (object)|주시면서=주다 as she gave|보면=보다 when you see|생각하라고=생각하다 to think of|하셨어=하다 she said|한참 for a while|없다가=없다 (after) being without|전화하자=전화하다 let's call|놓고=놓다 putting|쏟아졌어요=쏟아지다 poured down|없는=없다 without|책방 bookshop|들어갔어요=들어가다 went in|주인 owner|할아버지 grandpa; old man|신문 newspaper|보렴=보다 have a look|그칠=그치다 will stop|작지만=작다 small, but|천장 ceiling|쌓여=쌓이다 piled up|하얀=하얗다 white|구경하던=구경하다 who was browsing|실수로 by mistake|몇 a few|권 (counting books)|떨어뜨렸어요=떨어뜨리다 dropped|싫다는=싫다 that said "I don't like it"|쳐다봤어요=쳐다보다 stared at|괜찮아=괜찮다 it's all right|저 that; I (humble)|녀석 fellow; little one|저런=저렇다 that kind of|얼굴이야 has (that) face|발견했어요=발견하다 found|잡으려는=잡다 about to take|순간 moment|잡았어요=잡다 took hold of|여자아이 girl|내 I; my|봤어=보다 saw|먼저야 it was first|의자 chair|개란다 there are (…of them)|읽는=읽다 reading|게 the thing|어떠니=어떻다 how about it?|싶은=싶다 who wants to|모르는=모르다 unfamiliar|마을 village|살았어요=살다 lived|아는=알다 who knows (how)|될=되다 will work|거라고 (saying) it would|했지만=하다 said, but|연습했어요=연습하다 practised|나 I; me|비슷해=비슷하다 is like|끄덕였어요=끄덕이다 nodded|나오자=나오다 when (it) came up|알아=알다 I know|잔 cup (counting)|가져오셨어요=가져오다 brought (polite)|젊었을=젊다 (when I) was young|아내 wife|만났단다=만나다 I met, you know|왔지=오다 it was (raining)|그쳤지만=그치다 stopped, but|아직 still; not yet|끝나지=끝나다 finish|올래=오다 will you come?|올려놓고=올려놓다 putting on top|너희 you two|위해 for|남겨=남기다 saving|둘게=두다 I'll keep|하셨어요=하다 said (polite)|하늘 sky|좋다고=좋다 that it is good|늦게 late|오세요=오다 comes (polite)|메뉴 menu|일찍 early|주세요=주다 gives (polite)|차례야 it's (my) turn|인터넷 the internet|쉬워요=쉽다 is easy|이십 twenty|분이면 in (…) minutes|돼요=되다 it's done|채소 vegetables|이것저것 this and that|사고=사다 buying|오니=오다 when (he) got (home)|여섯 six|만났어요=만나다 met|요리할=요리하다 to cook|당연하지=당연하다 of course|소금 salt|웃기만=웃다 only laughing|하고=하다 did, and|아무 any (not any)|어려웠어요=어렵다 was hard|색깔 colour|짰어요=짜다 was salty|넣었더니=넣다 after putting in|달고=달다 sweet, and|바닥 floor|울상 a tearful face|됐어요=되다 became|와서=오다 came and|맡더니=맡다 sniffed, then|도망갔어요=도망가다 ran away|돌아오셨어요=돌아오다 came back (polite)|목소리 voice|미안해=미안하다 I'm sorry|만들었어=만들다 made|드시고 ate (polite), and|웃으셨어요=웃다 smiled (polite)|짜고=짜다 salty, and|다네=달다 sweet, I see|중 among|썰고=썰다 cut, and|넣는=넣다 adding|요리하면서=요리하다 while cooking|어릴=어리다 (of being) little|요리한=요리하다 (that she) cooked|설탕인 (that it) was sugar|잔뜩 lots|넣었대요=넣다 she said she put in|정말이야 it's true|놀리셔=놀리다 teases (me)|어린=어리다 young|시절 days; time of life|저녁밥 dinner|끝났지만=끝나다 ended, but|행복했어요=행복하다 were happy|문밖 outside the door|들렸어요=들리다 was heard|열어=열다 opening|작았고=작다 was small, and|젖은=젖다 wet|채 still (in that state)|조심스럽게 carefully|안아=안다 holding in the arms|허겁지겁 hungrily; in a hurry|고팠나=고프다 must have been hungry|봐요=보다 it seems|나서 after|싫은=싫다 not wanting|곳 place|졸졸 (following) close behind|따라왔어요=따라오다 followed|씻을=씻다 (when) washing|기다렸어요=기다리다 waited|읽을=읽다 (when) reading|앉았어요=앉다 sat|화 anger|내지=내다 show (anger)|오히려 instead|살고=살다 to live|싶었지만=싶다 wanted to, but|분명 surely|찾고=찾다 looking for|있을=있다 will be|보슬 Boseul (a name: drizzle)|이름 name|지어=짓다 giving (a name)|지으면=짓다 once you give|헤어지기=헤어지다 saying goodbye|힘들다는=힘들다 that it is hard|알면서=알다 even while knowing|말이에요 I mean|전단지 flyer|만들어서=만들다 made and|붙였어요=붙이다 put up|데리고=데리다 (keeping) with me|쓰고=쓰다 writing|전화번호 phone number|지나고=지나다 passed, and|이틀 two days|지나도=지나다 even after (…) passed|연락 word; a call|그런=그렇다 that kind of|드는=들다 that comes (to mind)|싫었어요=싫다 did not like|사흘째 the third day|되는=되다 that was|울렸어요=울리다 rang|아빠 dad|함께 together|보자마자=보다 as soon as (it) saw|울면서=울다 while crying|끄덕였지만=끄덕이다 nodded, but|언제든지 any time|와도=오다 you may come|듣고=듣다 hearing|편해졌어요=편하다 felt easier|닫히자=닫히다 when (it) closed|조용해졌어요=조용하다 became quiet|덕분 thanks to|돌아갔다는=돌아가다 that (it) went back|걸요 that… (you see)|열리자=열리다 when (it) opened|뛰어나와서=뛰어나오다 ran out and|발 foot|폴짝폴짝 hop, hop|뛰었어요=뛰다 jumped|잊지=잊다 forget|않았던=않다 had not|생신 birthday (polite)|걸려요=걸리다 takes (time)|타자마자=타다 as soon as (he) got on|마시더니=마시다 drank, and then|잠들어=잠들다 falling asleep|버렸어요=버리다 (and was gone): completely|종이 paper|꺼내서=꺼내다 took out and|쓰려고=쓰다 to try to write|고민했지만=고민하다 thought hard, but|쓴=쓰다 that (he) wrote|-뿐이었어요 was only|보다가=보다 while watching|스르르 gently (falling asleep)|잠들었어요=잠들다 fell asleep|떴을=뜨다 (when he) opened (eyes)|거의 almost (no)|큰일 big trouble|났다=나다 happened: oh no!|내릴=내리다 to get off|역 station|지나쳤어=지나치다 we passed it|얼른 quickly|내렸어요=내리다 got off|-이었고 was, and|겁먹은=겁먹다 scared|걱정하지=걱정하다 worry|마=말다 don't|있잖아=있다 you've got (me)|사실 in fact|무서웠어요=무섭다 was scared|불 light|켜져 lit|아래 under|쪽 side|놀랐어요=놀라다 was surprised|이런=이렇다 this kind of|트럭 truck|가냐고=가다 (asking) where they were going|물으시더니=묻다 asked, then|차 car; tea|태워=태우다 giving a ride|말씀하셨어요=말씀하다 said (polite)|지나친=지나치다 passed|걸었지=걷다 walked|무서웠는데=무섭다 was scary, but|지금 now|생각하면=생각하다 when I think of it|재미있는=재미있다 fun|-이었어 was|될까요=되다 will it be?|도착하니=도착하다 when they arrived|열 ten; fever|기다리고=기다리다 waiting|상 table|따뜻했어요=따뜻하다 was warm|데웠단다=데우다 I warmed it up|하시며=하다 saying (polite)|준=주다 that (you) gave|선물이야 is a present|반 class; half|새 new; bird|부산 Busan (a city)|맨 the very|선생님 teacher|반갑게 warmly|맞아=맞다 welcome (her); that's right|안녕 hi|누군가 someone|들려=들리다 can be heard|하며=하다 saying|빨개졌어요=빨갛다 turned red|쉬는=쉬다 resting (쉬는 시간: break time)|등교 going to school|생각났어요=생각나다 remembered|둘씩 in twos|아이들 the children|찾았지만=찾다 found, but|가고=가다 to go|놀림 teasing|받을까=받다 might get|봐=보다 (for fear) that|일어나지=일어나다 stand up|점심시간 lunch time|도시락 lunch box|있는데=있다 I have, so|먹을래=먹다 want to eat?|바꿔=바꾸다 swapping|먹자=먹다 let's eat|이야기했어요=이야기하다 talked|좋아했어요=좋아하다 liked|못해=못하다 am not good at|줄게=주다 I'll (do it for you)|웃음 laughter; a smile|끝나고=끝나다 after (it) ended|그걸 that (object)|달려와서=달려오다 ran over and|함께했어요=함께하다 joined in|있으니까=있다 since (they) were|많아졌어요=많다 became more|헤어지는=헤어지다 of parting|울었대요=울다 she said they cried|생겼을까=생기다 has (she) got?|생각하고=생각하다 thinking|생겼으면=생기다 if (she) has|좋겠어=좋다 I hope|생겼으니까=생기다 because I got one|갈=가다 (when) going|무슨 what kind of|뜻이야 does it mean|뛰어갔어요=뛰어가다 ran off|뒷자리 the back seat|옆자리 the next seat|정상 the summit|올라갈=올라가다 will climb|병 bottle; illness|작았어요=작다 was small|챙겼어=챙기다 did you pack?|짐 luggage; load|많으면=많다 if there is a lot|느려져=느리다 you get slow|뛰어가서=뛰어가다 ran ahead and|피어=피다 blooming|멈춰=멈추다 stopping|서서=서다 standing|불어서=불다 blew, so|나무 tree|날아갔어요=날아가다 flew off|어 hey!|내려다봤어요=내려다보다 looked down at|주자=주다 when (he) gave|툭 with a flick|밀어=밀다 pushing|중간 halfway|바위 rock|힘들고=힘들다 worn out, and|말라서=마르다 dry (목이 말라서: thirsty)|걸음 step|없이 without|건넸어요=건네다 handed over|꿀꺽꿀꺽 gulp, gulp|맞았어=맞다 was right|싶다며=싶다 you said you wanted|저었어요=젓다 shook (his head)|일등 first place|되려는=되다 trying to be|약해=약하다 weak|보일까=보이다 might look|무서워서라고=무섭다 (said it was) because he was scared|아니어도=아니다 even if (you're) not|도착했어요=도착하다 arrived|노을 the sunset glow|빨갛고=빨갛다 red, and|뛰어왔으면=뛰어오다 if (I) had run up|볼=보다 to see (with)|없었겠다=없다 there would have been no|사는=사다 treating; buying|늘 always|도와줘서=도와주다 for helping|고마웠거든요=고맙다 because he was grateful|나가기=나가다 going out|갈아입었어요=갈아입다 changed (clothes)|좋았고=좋다 was good, and|했고=하다 did, and|오래오래 for a long, long time|갔으면=가다 if (it) would last|좀 a bit|달라=다르다 are different|웃고=웃다 smiling|나니=나다 once (they) had|삼만 thirty thousand|확 all at once|뜨거워졌어요=뜨겁다 grew hot|꺼져=꺼지다 switched off|뭐라고 (as) what|생각할까=생각하다 will (she) think?|잠깐만 just a moment|사장님 the boss; owner|하면=하다 if (I) do|보더니=보다 looked, then|많은데=많다 there are a lot, you know|커다란=커다랗다 huge|앞치마 apron|두르고=두르다 putting on|씻기=씻다 washing|십 ten|분 minutes; (polite) person|돼서=되다 had passed|접시 plate|떨어져=떨어지다 falling|깨졌어요=깨지다 broke|시간이다 it is (…) hours|멈추지=멈추다 stop|내고=내다 paying|진짜 really|미안하다고=미안하다 (saying) sorry|재미있었어=재미있다 was fun|깨지는=깨지다 breaking|들었어=듣다 heard|생각했어=생각하다 thought|애 kid|-한테 to (a person)|주려고=주다 in order to give|하는구나=하다 (so he) does…|확인하기로=확인하다 to check|달 month|대회 contest|열려요=열리다 is held|나가기로=나가다 to take part|못해요=못하다 is not good at|들은=듣다 who heard|속상했지만=속상하다 was upset, but|대신 instead|달라고=달다 asking (her) to|좋아=좋다 all right|연습해야=연습하다 you have to practise|시작하기=시작하다 starting|나가고=나가다 to take part|웃어서=웃다 because (he) laughed|그랬어=그렇다 it was like that|있는지=있다 whether (I) can|시작하자=시작하다 let's start|둘째 second|마찬가지 the same|지나자=지나다 after (…) passed|그만두고=그만두다 to give up|싶어졌어요=싶다 began to want to|영상 video|늘었던=늘다 had improved|배울=배우다 (when) learning|여러 several|어렵다고=어렵다 that it is hard|느끼는=느끼다 feeling|못해서=못하다 because you can't|늘고=늘다 improving|있어서야=있다 it's because you are|지치는=지치다 tiring|전날 the day before|떨려서=떨리다 nervous, so|오지=오다 come|문자 text message|갈게=가다 I'll come|힘내=힘내다 you can do it!|가슴 chest; heart|두근두근했어요=두근두근하다 was pounding|삼등 third place|기쁜=기쁘다 happy|들어=들다 lifting; entering|부르고=부르다 calling|의미 meaning|다가와서=다가오다 came up and|쑥스럽게 shyly|줄래=주다 will you…?|친구들 friends|영화 film|했는데=하다 had (planned), but|아프고=아프다 hurt, and|나고=나다 had (a fever), and|아무것도 nothing (at all)|먹기=먹다 eating|재미있게 enjoying it|놀아=놀다 have fun|누웠어요=눕다 lay down|좋아서=좋다 good, so|다들 everyone|신나게 excitedly|놀고=놀다 playing|외로웠어요=외롭다 was lonely|점심때 around lunch|초인종 doorbell|서=서다 standing|있지만=있다 can, but|아픈=아프다 sick|기다릴=기다리다 to wait|없잖아=없다 you can't, can you?|약 medicine|간호 nursing (someone ill)|맡겨=맡기다 leave it to|반이나 as much as half|둘러보고=둘러보다 looking around|열고=열다 opening|치웠어요=치우다 tidied away|원래 usually; always|이래=이렇다 is it like this?|지저분해=지저분하다 is messy|곧 soon|삼십 thirty|이상한=이상하다 strange|나왔어요=나오다 came out|파 spring onion|왜인지 for some reason|감고=감다 closing (eyes)|나자=나다 once (they) had|아팠을=아프다 (when I) was sick|줬잖아=주다 you did (for me), remember?|기억나=기억나다 do you remember?|완전히 completely|잊고=잊다 forgotten|잊었어=잊다 forgot|줬어=주다 you did (for me)|일어나=일어나다 getting up|어깨 shoulder|담요 blanket|덮여=덮이다 covered|놓여=놓이다 placed|나아=낫다 get well|가끔 sometimes|나쁘지=나쁘다 bad|않다고=않다 that it is not|울었어요=울다 sang; cried|맑았어요=맑다 was clear`.split('|');
  for (const x of G) { const [t, g] = entry(x.trim()); const [w, b] = t.split('='); home[w] = g; if (b) base[w] = b; }
  for (const p of [',', '.', '!', '?', '“', '”']) home[p] = '';
  /* Whole stories (from ShiHanzi 3.45.417): [title, English, level of its Korean (1-3), paragraphs]. A paragraph starts
     with the shortest length it belongs to: 2 is in every length, 5 in the 5 and 10 minute ones, 10 only in the longest, so
     every length reads as a whole story. {gaps} take your words; tokens are separated by spaces */
  const T = [
    ['장보기', 'An evening at the supermarket', 1, [
      [2, '금요일 저녁 , 시시 -은 호야 -과 마트 -에 갔어요 .', '오늘 -은 집 -에서 같이 저녁 -을 만들 거예요 .', '시시 -의 쪽지 -에 -은 “ {dish} , {fruit} , {drink} ” -이라고 적혀 있었어요 .'],
      [5, '마트 -은 시시 -의 집 -에서 가까워요 .', '가는 길 -에 호야 -은 “ 배고파 ! 빨리 가자 ! ” -이라고 했어요 .', '호야 -은 오늘 바빠서 점심 -을 못 먹었어요 .'],
      [10, '저녁 마트 -에 -은 사람 -이 정말 많았어요 .', '호야 -은 빨리 걸으면서 아무거나 바구니 -에 넣었어요 .', '“ 이것 -도 맛있겠다 ! 저것 -도 사자 ! ”', '시시 -은 웃으면서 말했어요 .', '“ 우리 돈 -이 많지 않아 . 쪽지 -에 있는 것 -만 사자 . ”'],
      [10, '{fruit} 코너 -에서 -은 아주머니 -이 “ 한번 드셔 보세요 ! ” -이라고 했어요 .', '호야 -은 하나 먹고 , 또 하나 먹고 , 하나 더 먹었어요 .', '아주머니 -이 계속 쳐다보자 호야 -은 민망해서 {fruit} -을 두 봉지 -이나 샀어요 .'],
      [5, '{fruit} -도 {drink} -도 금방 찾았어요 .', '그런데 {dish} 코너 앞 -에서 문제 -이 생겼어요 .'],
      [2, '{dish} -은 딱 하나 남아 있었어요 .', '“ 반값 ” 스티커 -도 붙어 있었어요 .', '그때 옆 -에서 할머니 -도 {dish} -을 보고 계셨어요 .', '시시 -은 잠깐 생각하다가 “ 할머니 , 가져가세요 . ” -이라고 했어요 .'],
      [10, '호야 -은 실망했어요 .', '“ 그럼 우리 저녁 -은 어떡해 ? ”', '“ 다른 거 만들면 돼 . 너 -하고 같이 만들면 뭐든 맛있어 . ”'],
      [5, '할머니 -은 정말 기뻐하셨어요 .', '“ 오늘 손자 -이 집 -에 오는데 , {dish} -을 제일 좋아하거든 . 고마워 ! ”', '그리고 가방 -에서 사탕 -을 꺼내 시시 -에게 주셨어요 .'],
      [10, '계산하고 나오니까 비 -이 내리고 있었어요 .', '두 사람 -은 우산 -이 없었어요 .', '“ 뛰자 ! ” 호야 -이 말했어요 .', '열심히 뛰었지만 비 -이 더 빨랐어요 .', '집 -에 도착했을 때 -은 옷 -이 다 젖어 있었어요 .'],
      [2, '집 -에 돌아와서 두 사람 -은 같이 요리했어요 .', '{dish} -은 없었지만 저녁 -은 정말 맛있었어요 .'],
      [10, '밥 -을 다 먹고 두 사람 -은 소파 -에 앉아 {drink} -을 마셨어요 .', '“ 아까 그 할머니 , 우리 할머니 -하고 닮았어 . ” 호야 -이 작게 말했어요 .', '“ 보고 싶어 ? ” 시시 -이 묻자 호야 -은 고개 -을 끄덕이고 전화 -을 걸었어요 .'],
      [10, '할머니 댁 -은 너무 멀어서 호야 -은 일 년 동안 가지 못했어요 .', '전화 속 할머니 -은 “ 밥 -은 먹었니 ? ” -이라고 물으셨어요 .', '“ 네 , 오늘 -은 친구 -하고 먹었어요 . 정말 맛있었어요 . ”', '호야 -은 시시 -을 보면서 계속 웃었어요 .'],
      [2, '호야 -은 “ 다음 주 금요일 -에 -도 마트 가자 ! ” -이라고 했어요 .'],
    ]],
    ['케이크', "Hoya's birthday cake", 1, [
      [2, '내일 -은 호야 -의 생일 -이에요 .', '시시 -은 {gift} -을 선물하고 싶었어요 .', '그런데 지갑 -에 -은 천 원 -밖에 없었어요 .'],
      [5, '시시 -은 백화점 -에 가 봤어요 .', '백화점 {gift} -은 정말 멋있었지만 너무 비쌌어요 .', '“ 어떡하지 ? ”'],
      [10, '다음 -에 -은 시장 -에 갔어요 .', '시장 물건 -은 더 쌌지만 그래도 만 원 -이 넘었어요 .', '가게 아저씨 -이 “ 누구 -에게 줄 거니 ? ” -이라고 물었어요 .', '“ 제일 친한 친구 -이에요 . ”', '아저씨 -은 웃으며 말했어요 .', '“ 그럼 너 -만 줄 수 있는 걸 줘 . ”'],
      [10, '시시 -은 엄마 -에게 전화했어요 .', '“ 선물 -은 비싸지 않아도 돼 . 마음 -이 제일 중요해 . ”', '시시 -은 오래 생각했어요 .'],
      [2, '그래서 직접 케이크 -을 만들기로 했어요 .'],
      [5, '계란 -과 우유 -과 설탕 -을 샀어요 .', '첫 번째 케이크 -은 모양 -이 이상했어요 .', '두 번째 -은 너무 달았어요 .', '세 번째 -에 드디어 성공했어요 !'],
      [10, '부엌 -은 온통 계란 -과 우유 천지 -이었어요 .', '집 -에 돌아온 엄마 -은 시시 -의 얼굴 -을 보고 크게 웃었어요 .', '“ 도와줄까 ? ”', '“ 아니 , 이 케이크 -은 혼자 만들 거야 . ”'],
      [10, '케이크 위 -에 “ 축하해 ” -이라고 썼어요 .', '작은 호랑이 -도 그렸어요 .', '그런데 잘 못 그려서 호랑이 -은 고양이 -처럼 보였어요 .', '시시 -은 밤늦게까지 자지 않았어요 .'],
      [2, '다음 날 , 케이크 -을 본 호야 -은 “ {happy} ! ” -이라고 크게 말했어요 .'],
      [10, '“ 이 고양이 , 귀엽다 ! ”', '“ 고양이 아니야 . 너야 ! ”', '모두 웃었어요 .', '호야 -은 케이크 -을 나눠 주고 , 제일 큰 조각 -을 시시 -에게 줬어요 .'],
      [10, '그리고 호야 -은 오래된 사진 -을 꺼냈어요 .', '사진 속 -에서 아주 작은 호야 -과 아주 작은 시시 -이 나란히 앉아 있었어요 .', '둘 -의 얼굴 -은 크림 범벅 -이었어요 .', '“ 이게 우리 첫 생일 파티야 . ”', '“ 그때 -도 네 -이 제일 많이 먹었어 . ”'],
      [5, '호야 -은 “ 선물 -을 주는 사람 -은 많지만 , 케이크 -을 만들어 주는 친구 -은 너 -밖에 없어 . ” -이라고 했어요 .'],
      [2, '호야 -에게 이번 생일 -은 최고 -의 생일 -이었어요 .'],
    ]],
    ['분실물', 'Something lost', 1, [
      [2, '아침 -에 일어나니 시시 -의 {carry} -이 없었어요 .', '할머니 -에게 받은 소중한 {carry} -이었어요 .', '책상 위 -도 , 침대 밑 -도 찾아봤지만 없었어요 .'],
      [5, '문 뒤 -에서 나온 건 오래전 -에 잃어버린 양말 한 짝 -이었어요 .'],
      [10, '시시 -은 앉아서 어제 일 -을 생각했어요 .', '아침 -에 -은 {town} -에 갔고 , 점심 -은 식당 -에서 먹었고 , 오후 -에 -은 수아 -하고 {drink} -을 마셨어요 .', '“ {carry} -은 어디 -에 있을까 ? ”'],
      [5, '먼저 {town} -에 가서 물어봤어요 .', '“ 혹시 여기 -에 {carry} -이 없었어요 ? ”', '“ 아니요 , 못 봤어요 . ”', '다음 -에 -은 식당 -에 갔어요 .', '직원 -은 열쇠 -과 지갑 -을 보여 줬지만 , {carry} -은 없었어요 .'],
      [10, '그다음 -에 -은 경찰서 -에 갔어요 .', '경찰 아저씨 -은 “ 어제 강아지 -이 뭔가 물고 뛰어가던데 . ” -이라고 했어요 .', '시시 -은 온 동네 -을 돌아다니다가 겨우 그 강아지 -을 찾았어요 .', '강아지 -이 물고 있던 건 낡은 신발 -이었어요 .'],
      [10, '벌써 저녁 -이었어요 .', '시시 -은 지치고 속상했어요 .', '“ 할머니 -이 알면 정말 슬퍼하실 텐데 . ”'],
      [2, '그때 수아 -에게 전화 -이 왔어요 .', '“ 네 {carry} , 우리 집 -에 있어 ! 어제 두고 갔잖아 . ”', '시시 -은 바로 달려갔어요 .'],
      [5, '“ 어제 -은 계속 이야기하다가 그냥 갔잖아 . ” 수아 -이 웃었어요 .', '시시 -은 너무 부끄러웠어요 .'],
      [10, '고마워서 시시 -은 수아 -에게 {dish} -을 사 줬어요 .', '두 사람 -은 먹으면서 많이 웃었어요 .', '“ 내일 -도 뭐 하나 두고 가 . ”'],
      [10, '밥 -을 먹다가 수아 -이 물었어요 .', '“ 이 {carry} -이 왜 그렇게 중요해 ? ”', '시시 -은 잠깐 생각했어요 .', '“ 어렸을 때 할머니 댁 -에서 살았어 . ”', '“ 떠나는 날 -에 이걸 주시면서 , 이걸 보면 할머니 -을 생각하라고 하셨어 . ”', '수아 -은 한참 말 -이 없다가 “ 오늘 밤 -에 할머니 -에게 전화하자 . ” -이라고 했어요 .'],
      [2, '밤 -에 시시 -은 {carry} -을 책상 위 -에 놓고 , 한 번 더 보고 잠 -이 들었어요 .'],
    ]],
    ['빗속 책방', 'The bookshop in the rain', 2, [
      [2, '오후 -에 갑자기 비 -이 쏟아졌어요 .', '우산 -이 없는 시시 -은 작은 책방 -에 들어갔어요 .', '책방 안 -은 아주 조용했어요 .'],
      [5, '주인 할아버지 -은 신문 -을 읽고 계셨어요 .', '“ 천천히 보렴 . 이 비 -은 금방 안 그칠 거야 . ”'],
      [10, '책방 -은 작지만 책 -은 천장 -까지 쌓여 있었어요 .', '책 위 -에 -은 하얀 고양이 -이 자고 있었어요 .', '책 -을 구경하던 시시 -은 실수로 몇 권 -을 떨어뜨렸어요 .', '고양이 -이 일어나서 싫다는 얼굴 -으로 시시 -을 쳐다봤어요 .', '“ 괜찮아 . 저 녀석 -은 매일 저런 얼굴이야 . ” 할아버지 -이 말했어요 .'],
      [2, '시시 -은 아주 오래된 책 -을 발견했어요 .', '책 -을 잡으려는 순간 , 다른 손 -도 같은 책 -을 잡았어요 .', '수아 -이라는 여자아이 -이었어요 .'],
      [10, '“ 내 -이 먼저 봤어 . ” 수아 -이 말했어요 .', '“ 아니야 , 내 -이 먼저야 . ”', '할아버지 -은 웃으며 말했어요 .', '“ 책 -은 한 권 , 의자 -은 두 개란다 . 같이 읽는 게 어떠니 ? ”'],
      [2, '두 사람 -은 앉아서 그 책 -을 같이 읽었어요 .'],
      [5, '{skill} -을 배우고 싶은 강아지 -의 이야기 -이었어요 .', '수아 -은 빨리 읽고 , 시시 -은 천천히 읽었어요 .', '모르는 말 -은 수아 -이 알려 줬어요 .'],
      [10, '이야기 속 강아지 -은 작은 마을 -에 살았어요 .', '그 마을 -에 -은 {skill} -을 할 줄 아는 사람 -이 없었어요 .', '모두 안 될 거라고 했지만 , 강아지 -은 매일 아침 연습했어요 .', '거기 -까지 읽고 시시 -은 “ 이 강아지 , 나 -하고 비슷해 . ” -이라고 했어요 .', '“ 너 -도 배우고 싶어 ? ”', '시시 -은 잠깐 생각하다가 고개 -을 끄덕였어요 .'],
      [10, '“ {any} ” -이라는 말 -이 나오자 시시 -은 “ 이 말 -은 알아 ! ” -이라고 했어요 .', '수아 -은 시시 -을 보고 웃었어요 .', '할아버지 -은 {drink} -을 두 잔 가져오셨어요 .', '“ 나 -도 젊었을 때 여기 -에서 아내 -을 만났단다 . 그날 -도 비 -이 왔지 . ”'],
      [2, '비 -은 그쳤지만 책 -은 아직 끝나지 않았어요 .', '수아 -은 “ 내일 -도 이 시간 -에 올래 ? ” -이라고 물었어요 .', '시시 -은 고개 -을 끄덕였어요 .'],
      [5, '할아버지 -은 책 -을 책상 위 -에 올려놓고 “ 너희 -을 위해 남겨 둘게 . ” -이라고 하셨어요 .'],
      [10, '집 -에 가는 길 , 하늘 -이 다시 맑았어요 .', '시시 -은 노래 -을 부르면서 걸었어요 .'],
      [2, '그날 밤 , 시시 -은 비 오는 날 -도 참 좋다고 생각했어요 .'],
    ]],
    ['저녁밥', 'Cooking for the first time', 1, [
      [2, '오늘 -은 엄마 -이 일 때문에 늦게 오세요 .', '시시 -은 엄마 -을 위해 저녁 -을 만들고 싶었어요 .', '메뉴 -은 엄마 -이 제일 좋아하는 {dish} -이에요 .'],
      [5, '엄마 -은 매일 아침 일찍 일어나서 시시 -의 밥 -을 해 주세요 .', '“ 오늘 -은 내 차례야 . ” 시시 -은 생각했어요 .'],
      [5, '그런데 시시 -은 {dish} -을 한 번 -도 만든 적 -이 없었어요 .', '인터넷 -에 -은 “ 아주 쉬워요 ! 이십 분이면 돼요 ! ” -이라고 적혀 있었어요 .'],
      [10, '집 -에 채소 -이 없어서 먼저 마트 -에 갔어요 .', '이것저것 사고 , 엄마 -이 좋아하는 {fruit} -도 샀어요 .', '집 -에 오니 벌써 여섯 시 -이었어요 .'],
      [10, '마트 -에서 -은 수아 -을 만났어요 .', '“ 너 , 요리할 줄 알아 ? ”', '“ 당연하지 ! ” 시시 -은 큰 소리 -으로 말했어요 .', '수아 -은 바구니 안 -을 봤어요 .', '설탕 -이 세 봉지 , 소금 -이 두 봉지 .', '수아 -은 웃기만 하고 아무 말 -도 안 했어요 .'],
      [2, '요리 -은 생각 -보다 훨씬 어려웠어요 .', '한 시간 뒤 , 부엌 -은 물 -과 소금 천지 -이었어요 .'],
      [5, '{dish} -은 색깔 -이 아주 이상했어요 .', '한 입 먹어 보니 너무 짰어요 !', '설탕 -을 많이 넣었더니 이번 -에 -은 달고 짰어요 .'],
      [10, '시시 -은 바닥 -에 앉아서 울상 -이 됐어요 .', '고양이 -이 와서 냄새 -을 맡더니 바로 도망갔어요 .'],
      [2, '그때 엄마 -이 돌아오셨어요 .', '시시 -은 작은 목소리 -으로 “ 엄마 , 미안해 . 잘 못 만들었어 . ” -이라고 했어요 .', '엄마 -은 한 입 드시고 천천히 웃으셨어요 .'],
      [5, '“ 조금 짜고 조금 다네 . 그런데 오늘 먹은 것 중 -에서 제일 맛있다 . ”'],
      [10, '그리고 엄마 -은 가르쳐 주셨어요 .', '채소 -은 먼저 씻고 , 그다음 -에 썰고 , 소금 -은 조금씩 넣는 거예요 .', '두 번째 {dish} -은 고양이 -도 먹고 싶어 했어요 .'],
      [10, '요리하면서 엄마 -은 어릴 때 이야기 -을 해 주셨어요 .', '처음 요리한 날 , 설탕인 줄 알고 소금 -을 잔뜩 넣었대요 .', '“ 정말 ? ”', '“ 정말이야 . 할머니 -은 아직 -도 놀리셔 . ”', '두 사람 -은 한참 웃었어요 .', '시시 -은 어린 시절 -의 엄마 -을 처음 만난 것 같았어요 .'],
      [2, '그날 저녁밥 -은 아주 늦게 끝났지만 , 두 사람 -은 정말 행복했어요 .'],
    ]],
    ['꼬마 손님', 'The little visitor', 2, [
      [2, '밤 -에 문밖 -에서 작은 소리 -이 들렸어요 .', '문 -을 열어 보니 {pet} -이 있었어요 .', '{pet} -은 아주 작았고 , 비 -에 젖은 채 시시 -만 쳐다봤어요 .'],
      [5, '시시 -은 수건 -으로 조심스럽게 안아 올렸어요 .', '물 -과 먹을 것 -을 주니까 허겁지겁 먹었어요 .', '배 -이 정말 고팠나 봐요 .'],
      [10, '다 먹고 나서 {pet} -은 혼자 있기 싫은 것 같았어요 .', '시시 -이 가는 곳 -마다 졸졸 따라왔어요 .', '씻을 때 -은 문 앞 -에서 기다렸어요 .', '책 -을 읽을 때 -은 책 위 -에 앉았어요 .', '하지만 시시 -은 화 -을 내지 않았어요 .', '오히려 사진 -을 잔뜩 찍었어요 .'],
      [2, '시시 -은 같이 살고 싶었지만 , “ 분명 가족 -이 찾고 있을 거야 . ” -이라고 생각했어요 .'],
      [10, '그날 밤 {pet} -은 시시 -의 침대 옆 -에서 잤어요 .', '시시 -은 “ 보슬 ” -이라는 이름 -도 지어 줬어요 .', '이름 -을 지으면 헤어지기 더 힘들다는 걸 알면서 -도 말이에요 .'],
      [5, '다음 날 , 호야 -하고 전단지 -을 만들어서 공원 -과 마트 앞 -에 붙였어요 .'],
      [10, '전단지 -에 -은 “ {pet} -을 데리고 있어요 . ” -이라고 쓰고 전화번호 -도 적었어요 .', '하루 -이 지나고 , 이틀 -이 지나도 연락 -이 없었어요 .', '시시 -은 조금 기뻤어요 .', '그리고 그런 마음 -이 드는 자기 -이 싫었어요 .'],
      [2, '사흘째 되는 날 , 전화 -이 울렸어요 .', '작은 여자아이 -이 아빠 -하고 함께 왔어요 .', '{pet} -은 여자아이 -을 보자마자 달려갔어요 .'],
      [5, '여자아이 -은 울면서 웃었어요 .', '“ 이 아이 -을 좋아해요 ? ” 아이 -이 물었어요 .', '시시 -은 고개 -을 끄덕였지만 아무 말 -도 못 했어요 .'],
      [10, '아빠 -은 “ 토요일 -마다 언제든지 보러 와도 돼요 . ” -이라고 했어요 .', '그 말 -을 듣고 시시 -은 마음 -이 편해졌어요 .'],
      [2, '문 -이 닫히자 집 -은 아주 조용해졌어요 .', '하지만 시시 -은 알고 있었어요 .', '자기 덕분 -에 그 아이 -이 집 -에 돌아갔다는 걸요 .'],
      [10, '토요일 -에 시시 -은 일찍 일어나서 그림 -을 들고 여자아이 -의 집 -에 갔어요 .', '문 -이 열리자 {pet} -이 뛰어나와서 시시 발 앞 -에서 폴짝폴짝 뛰었어요 .', '그 아이 -은 시시 -을 잊지 않았던 거예요 .'],
    ]],
    ['지나친 역', 'The wrong station', 2, [
      [2, '토요일 -은 할머니 생신 -이에요 .', '시시 -은 호야 -하고 기차 -을 타고 할머니 댁 -에 갔어요 .', '가방 -에 -은 할머니 선물 -으로 산 {gift} -이 있었어요 .'],
      [10, '기차 -은 세 시간 걸려요 .', '호야 -은 타자마자 {fruit} -을 먹고 {drink} -을 마시더니 잠들어 버렸어요 .'],
      [10, '시시 -은 종이 -을 꺼내서 할머니 -에게 편지 -을 쓰려고 했어요 .', '한참 고민했지만 쓴 말 -은 “ 보고 싶었어요 . ” -뿐이었어요 .'],
      [5, '창밖 -의 산 -과 강 -을 보다가 시시 -도 스르르 잠들었어요 .'],
      [2, '눈 -을 떴을 때 -은 기차 -에 사람 -이 거의 없었어요 .', '“ 큰일 났다 ! 내릴 역 -을 지나쳤어 ! ”'],
      [5, '두 사람 -은 얼른 내렸어요 .', '아주 작은 역 -이었고 벌써 밤 -이었어요 .', '다음 기차 -은 내일 아침 -에 있었어요 .'],
      [10, '“ 어떡해 ? 또 배고파 . ” 호야 -이 겁먹은 목소리 -으로 말했어요 .', '“ 걱정하지 마 . 내 -이 있잖아 . ”', '사실 시시 -도 조금 무서웠어요 .'],
      [10, '역 -에 -은 작은 불 하나 -만 켜져 있었어요 .', '불 아래 앉아 보니 과자 -은 딱 하나 남아 있었어요 .', '호야 -은 과자 -을 보고 , 시시 -을 보고 , 큰 쪽 -을 시시 -에게 줬어요 .', '시시 -은 깜짝 놀랐어요 .', '이런 호야 -은 처음 -이었어요 .'],
      [2, '그때 트럭 아저씨 -이 두 사람 -을 발견했어요 .', '어디 가냐고 물으시더니 차 -으로 태워 주셨어요 .'],
      [5, '차 안 -에서 아저씨 -은 말씀하셨어요 .', '“ 나 -도 어릴 때 역 -을 지나친 적 -이 있어 . 그날 -은 정말 오래 걸었지 . ”'],
      [10, '“ 그날 -은 무서웠는데 , 지금 생각하면 제일 재미있는 날 -이었어 . ”', '“ 그럼 오늘 -도 재미있는 날 -이 될까요 ? ” 호야 -이 물었어요 .', '모두 웃었어요 .'],
      [2, '할머니 댁 -에 도착하니 열 시 -이었어요 .', '할머니 -은 계속 문 앞 -에서 기다리고 계셨어요 .'],
      [10, '상 위 -의 {dish} -은 아직 따뜻했어요 .', '“ 세 번 -이나 데웠단다 . ”'],
      [2, '{gift} -을 받은 할머니 -은 “ {happy} ! ” -이라고 하시며 웃으셨어요 .'],
      [5, '그리고 “ 너희 -이 와 준 게 제일 큰 선물이야 . ” -이라고 하셨어요 .'],
      [2, '그런데 호야 -은 벌써 또 먹고 있었어요 .'],
    ]],
    ['전학생', 'The new student', 1, [
      [2, '오늘 우리 반 -에 새 친구 -이 왔어요 .', '이름 -은 수아 , 부산 -에서 왔어요 .', '수아 -은 아무 말 -도 안 하고 맨 뒤 -에 혼자 앉아 있었어요 .'],
      [10, '선생님 -은 “ 모두 반갑게 맞아 주세요 . ” -이라고 하셨어요 .', '수아 -은 일어나서 아주 작게 “ 안녕 . ” -이라고 했어요 .', '누군가 “ 안 들려 ! ” -이라고 하며 웃었어요 .', '수아 -의 얼굴 -이 빨개졌어요 .'],
      [5, '쉬는 시간 -에 모두 밖 -에 놀러 나갔어요 .', '수아 -은 자리 -에 앉아서 창밖 -만 보고 있었어요 .', '시시 -은 자기 첫 등교 날 -이 생각났어요 .'],
      [10, '다음 시간 -에 -은 둘씩 짝 -을 지어 연습했어요 .', '다른 아이들 -은 금방 짝 -을 찾았지만 수아 -은 혼자 -이었어요 .', '시시 -은 옆 -의 호야 -을 보고 , 다시 수아 -을 봤어요 .', '가고 싶었지만 놀림 -을 받을까 봐 일어나지 못했어요 .'],
      [2, '점심시간 -에 시시 -은 도시락 -을 들고 수아 -에게 갔어요 .', '“ 나 {dish} 있는데 , 먹을래 ? ”'],
      [5, '수아 -은 시시 -을 보고 , {dish} -을 봤어요 .', '“ 나 -은 {fruit} 있어 . 바꿔 먹자 . ”'],
      [2, '두 사람 -은 먹으면서 이야기했어요 .', '알고 보니 수아 -도 {hobby} -을 좋아했어요 .'],
      [10, '“ 그런데 나 -은 {hobby} -을 잘 못해 . ” 시시 -이 말했어요 .', '“ 괜찮아 , 내 -이 가르쳐 줄게 . ” 수아 -은 웃었어요 .', '오늘 처음 본 웃음 -이었어요 .'],
      [5, '학교 -이 끝나고 두 사람 -은 같이 {hobby} -을 연습했어요 .', '그걸 본 호야 -도 달려와서 함께했어요 .'],
      [10, '저녁 -까지 같이 있으니까 수아 -은 점점 말 -이 많아졌어요 .', '부산 -에 -은 제일 친한 친구 -이 있는데 , 헤어지는 날 둘 -이 같이 울었대요 .', '“ 그 친구 -은 이제 새 친구 -이 생겼을까 ? ” 호야 -이 물었어요 .', '수아 -은 잠깐 생각하고 말했어요 .', '“ 생겼으면 좋겠어 . 나 -도 생겼으니까 . ”'],
      [10, '집 -에 갈 때 수아 -은 시시 -의 공책 -에 “ {any} ” -이라고 썼어요 .', '“ 이게 무슨 뜻이야 ? ”', '“ 내일 알려 줄게 ! ” 수아 -은 뛰어갔어요 .', '그날 밤 시시 -은 그 말 -을 몇 번 -이나 읽었어요 .'],
      [2, '다음 날 아침 , 수아 -은 뒷자리 -에 없었어요 .', '시시 -의 옆자리 -에 앉아 있었어요 .'],
    ]],
    ['산 정상', 'Up the mountain', 2, [
      [2, '일요일 -은 날씨 -이 아주 좋았어요 .', '시시 -은 호야 -하고 산 -에 갔어요 .', '“ 내 -이 제일 먼저 정상 -에 올라갈 거야 ! ” 호야 -이 말했어요 .'],
      [10, '시시 -의 가방 -에 -은 {fruit} -과 {dish} -과 물 두 병 -이 있었어요 .', '호야 -의 가방 -은 아주 작았어요 .', '“ 물 -은 챙겼어 ? ”', '“ 짐 -이 많으면 느려져 . ”'],
      [2, '호야 -은 빨리 뛰어가서 금방 안 보였어요 .', '시시 -은 천천히 걸었어요 .'],
      [5, '길 -에 -은 꽃 -이 피어 있고 새 -이 울었어요 .', '작은 다람쥐 -도 있었어요 .', '시시 -은 멈춰 서서 사진 -을 많이 찍었어요 .'],
      [10, '그때 바람 -이 불어서 시시 -의 모자 -이 나무 위 -으로 날아갔어요 .', '“ 어 ! 내 모자 ! ”', '다람쥐 -이 모자 옆 -에 앉아서 시시 -을 내려다봤어요 .', '시시 -이 {fruit} -을 하나 보여 주자 다람쥐 -이 모자 -을 툭 밀어 줬어요 .'],
      [2, '산 중간 -에서 호야 -이 큰 바위 -에 앉아 있었어요 .', '힘들고 목 -도 말라서 한 걸음 -도 못 걸었어요 .'],
      [5, '시시 -은 아무 말 없이 물 -을 건넸어요 .', '호야 -은 물 -을 꿀꺽꿀꺽 마시고 {dish} -도 먹었어요 .'],
      [10, '“ 미안해 . 네 말 -이 맞았어 . ” 호야 -이 작게 말했어요 .', '“ 제일 먼저 가고 싶다며 ? 빨리 가 . ” 시시 -이 웃었어요 .', '호야 -은 잠깐 생각하다가 고개 -을 저었어요 .'],
      [10, '호야 -은 뭐든 일등 -이 되려는 건 약해 보일까 봐 무서워서라고 했어요 .', '시시 -은 한참 말 -이 없었어요 .', '“ 내 앞 -에서 -은 일등 -이 아니어도 돼 . ”'],
      [2, '“ 같이 가자 . ” 호야 -이 말했어요 .', '네 시 -에 두 사람 -은 함께 정상 -에 도착했어요 .', '노을 때문에 하늘 -이 빨갛고 정말 예뻤어요 .'],
      [10, '호야 -은 한참 하늘 -을 보다가 말했어요 .', '“ 혼자 뛰어왔으면 같이 볼 사람 -이 없었겠다 . ”'],
      [5, '시시 -은 휴대폰 -으로 둘 -의 사진 -을 찍었어요 .'],
      [2, '그 사진 -은 지금 -도 시시 -의 책상 위 -에 있어요 .'],
    ]],
    ['밥값', 'Dinner without money', 2, [
      [2, '오늘 저녁 -은 시시 -이 수아 -에게 밥 -을 사는 날 -이에요 .', '수아 -이 늘 도와줘서 고마웠거든요 .'],
      [5, '시시 -은 좋은 식당 -을 골랐어요 .', '나가기 전 -에 거울 -을 한참 보고 , 옷 -도 두 번 -이나 갈아입었어요 .'],
      [5, '“ 오늘 -은 먹고 싶은 거 다 먹어 ! ”'],
      [2, '두 사람 -은 {dish} -과 {dish2} -과 {drink} -을 시켰어요 .'],
      [10, '{dish} -은 냄새 -이 정말 좋았고 , {dish2} -도 맛있었어요 .', '수아 -은 어릴 때 이야기 -을 했고 , 시시 -은 열심히 들었어요 .', '“ 이 시간 -이 오래오래 갔으면 좋겠다 . ” 시시 -은 생각했어요 .'],
      [10, '“ 너 오늘 좀 달라 . ”', '“ 뭐 -이 ? ”', '“ 계속 웃고 있잖아 . ”', '시시 -은 할 말 -이 없어서 또 웃었어요 .'],
      [2, '다 먹고 나니 직원 -이 “ 삼만 원 -이에요 . ” -이라고 했어요 .', '시시 -은 지갑 -을 찾았지만 없었어요 !', '지갑 -은 집 책상 위 -에 있었어요 .'],
      [5, '얼굴 -이 확 뜨거워졌어요 .', '휴대폰 -은 ? 휴대폰 -도 꺼져 있었어요 .', '“ 어떡하지 ? 수아 -이 나 -을 뭐라고 생각할까 ? ”'],
      [10, '시시 -은 수아 -에게 “ 잠깐만 . ” -이라고 하고 사장님 -에게 갔어요 .', '“ 사장님 , 지갑 -을 두고 왔어요 . 설거지 -을 하면 안 될까요 ? ”', '사장님 -은 시시 -을 한참 보더니 “ 그릇 -이 아주 많은데 . ” -이라고 하셨어요 .'],
      [10, '부엌 -에 -은 그릇 -이 산 -처럼 쌓여 있었어요 .', '시시 -은 커다란 앞치마 -을 두르고 씻기 시작했어요 .', '그런데 십 분 -도 안 돼서 접시 하나 -이 바닥 -에 떨어져 깨졌어요 .', '사장님 -은 바닥 -을 보고 , 시시 -을 보고 , “ 이제 두 시간이다 . ” -이라고 하셨어요 .'],
      [2, '그 모습 -을 본 수아 -은 웃음 -을 멈추지 못했어요 .', '수아 -은 돈 -을 내고 “ 다음 -에 -은 진짜 네 -이 사 . ” -이라고 했어요 .'],
      [5, '집 -에 가는 길 -에 시시 -은 계속 미안하다고 했어요 .', '“ 괜찮아 . 오늘 진짜 재미있었어 . ” 수아 -이 말했어요 .'],
      [10, '“ 접시 깨지는 소리 -도 들었어 . ” 수아 -이 또 말했어요 .', '“ 그때 생각했어 . 이 애 -은 나 -한테 밥 -을 사 주려고 뭐든 하는구나 . ”', '시시 -의 얼굴 -이 또 뜨거워졌어요 .'],
      [2, '시시 -은 다음 -부터 나가기 전 -에 지갑 -부터 확인하기로 했어요 .'],
    ]],
    ['대회', 'The big contest', 3, [
      [2, '다음 달 -에 학교 -에서 {hobby} 대회 -이 열려요 .', '시시 -은 나가기로 했지만 , 아직 {hobby} -을 잘 못해요 .', '그 말 -을 들은 호야 -은 “ 네 -이 ? 말 -도 안 돼 ! ” -이라고 하며 웃었어요 .'],
      [5, '시시 -은 속상했지만 아무 말 -도 하지 않았어요 .', '대신 수아 -에게 가르쳐 달라고 부탁했어요 .', '“ 좋아 . 대신 매일 연습해야 해 . ”'],
      [10, '시작하기 전 -에 수아 -이 물었어요 .', '“ 왜 나가고 싶어 ? 호야 -이 웃어서 ? ”', '“ 처음 -에 -은 그랬어 . 그런데 지금 -은 내 -이 할 수 있는지 알고 싶어 . ”', '수아 -은 고개 -을 끄덕였어요 .', '“ 좋아 , 시작하자 . ”'],
      [2, '첫날 -은 하나 -도 못했어요 .', '둘째 날 -도 마찬가지 -이었어요 .'],
      [10, '일주일 -이 지나자 시시 -은 그만두고 싶어졌어요 .', '“ 호야 말 -이 맞아 . 나 -은 안 돼 . ”', '수아 -은 아무 말 없이 휴대폰 -으로 첫날 영상 -을 보여 줬어요 .', '영상 -을 보다가 시시 -은 웃음 -이 났어요 .', '생각 -보다 훨씬 많이 늘었던 거예요 .'],
      [10, '수아 -은 이야기 하나 -을 더 해 줬어요 .', '수아 -도 뭔가 배울 때 -은 여러 번 울었대요 .', '“ 어렵다고 느끼는 건 네 -이 못해서 -이 아니야 . 늘고 있어서야 . ”'],
      [2, '시시 -은 아침 -에 -도 , 저녁 -에 -도 연습했어요 .'],
      [5, '지치는 날 -도 , 그만두고 싶은 날 -도 있었지만 다음 날 -에 -은 다시 연습했어요 .'],
      [10, '대회 전날 밤 , 시시 -은 떨려서 잠 -이 오지 않았어요 .', '그때 호야 -에게 문자 -이 왔어요 .', '“ 내일 보러 갈게 . 힘내 ! ”'],
      [2, '대회 날 , 시시 -은 너무 떨려서 가슴 -이 두근두근했어요 .', '일등 -은 못 했지만 삼등 -을 했어요 .'],
      [5, '그래도 시시 -에게 -은 제일 기쁜 날 -이었어요 .'],
      [10, '고개 -을 들어 보니 엄마 , 아빠 , 수아 -이 큰 소리 -으로 시시 -의 이름 -을 부르고 있었어요 .', '한 달 동안 -의 아침 -과 저녁 -이 모두 의미 -이 있었어요 .'],
      [2, '호야 -이 다가와서 쑥스럽게 “ 나 -도 가르쳐 줄래 ? ” -이라고 물었어요 .', '시시 -은 잠깐 생각하고 “ 좋아 . 대신 매일 연습해야 해 . ” -이라고 했어요 .'],
    ]],
    ['감기', 'Shi Shi has a cold', 3, [
      [2, '토요일 -에 친구들 -하고 영화 -을 보기로 했는데 , 시시 -은 감기 -에 걸렸어요 .', '머리 -이 아프고 열 -이 나고 아무것도 먹기 싫었어요 .'],
      [10, '시시 -은 호야 -에게 “ 미안해 , 오늘 못 가 . 재미있게 놀아 . ” -이라고 문자 -을 보냈어요 .', '그리고 혼자 침대 -에 누웠어요 .', '밖 -은 날씨 -이 좋아서 다들 신나게 놀고 있을 것 같았어요 .', '시시 -은 조금 외로웠어요 .'],
      [2, '점심때 초인종 -이 울렸어요 .', '문 앞 -에 호야 -과 수아 -이 서 있었어요 .'],
      [5, '“ 영화 -은 ? ” 시시 -이 물었어요 .', '“ 영화 -은 언제든지 볼 수 있지만 , 아픈 친구 -은 기다릴 수 없잖아 . ” 수아 -이 말했어요 .'],
      [10, '수아 -은 약 -을 , 호야 -은 {fruit} -을 가져왔어요 .', '“ 간호 -은 나 -한테 맡겨 ! ” -이라고 한 호야 -은 {fruit} -을 반이나 혼자 먹었어요 .'],
      [10, '수아 -은 방 -을 둘러보고 창문 -을 열고 바닥 -의 옷 -을 치웠어요 .', '“ 방 -이 원래 이래 ? ”', '“ 원래 -은 더 지저분해 . ” 호야 -이 말했어요 .', '“ 너 -은 조용히 해 ! ”'],
      [2, '“ 내 -이 죽 끓여 줄게 ! ” 호야 -이 말했어요 .'],
      [5, '곧 부엌 -에서 큰 소리 -이 났어요 .', '“ 괜찮아 , 괜찮아 ! ”', '삼십 분 뒤 , 호야 -은 이상한 죽 -을 들고 나왔어요 .'],
      [10, '죽 -에 -은 계란 -과 파 , 그리고 왜인지 {fruit} -도 들어 있었어요 .', '시시 -은 눈 -을 감고 한 입 먹었어요 .', '생각 -보다 맛있었어요 .'],
      [10, '다 먹고 나자 호야 -이 말했어요 .', '“ 전 -에 내 -이 아팠을 때 너 -도 와 줬잖아 . 기억나 ? ”', '시시 -은 완전히 잊고 있었어요 .', '“ 나 -은 안 잊었어 . 그날 네 -이 계속 옆 -에 있어 줬어 . ”'],
      [2, '오후 -에 -은 다 같이 영화 -을 봤어요 .', '중간 -에 시시 -은 잠 -이 들었어요 .', '일어나 보니 어깨 -에 담요 -이 덮여 있고 , 책상 -에 -은 따뜻한 물 -이 놓여 있었어요 .'],
      [5, '옆 -에 쪽지 -도 있었어요 .', '“ 빨리 나아 . 다음 주 -에 -은 같이 {town} -에 가자 . ”'],
      [2, '시시 -은 가끔 -은 감기 -도 나쁘지 않다고 생각했어요 .'],
    ]],
  ];
  // a fixed word that is also a gap word (마트, 공원 ...) means the same in both places
  for (const t of T) for (const p of t[3]) for (const line of p.slice(1)) for (const w of line.split(' ')) if (!(w in home) && w in gloss) home[w] = gloss[w];
  // 시시 wrote the new words “w” in the notebook
  const learn = ws => ['그', '후에', ',', '시시', '-은', '공책', '-에', ...ws.flatMap((w, i) => [...(i ? [','] : []), '“', w, '”']), '-이라고', '썼어요', '.'];
  const name = '시시';
  return { cat, gloss, home, base, T, kana: {}, learn, name };
})();
