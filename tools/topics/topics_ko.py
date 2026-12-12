"""ShiHangul's ready-made topic decks. Edit the lists here, then run from the repo root:

    python -X utf8 tools/topics/topics_ko.py

It checks every word against dict/ko-en.tsv, takes each word's pronunciation from there and its level from
dict/topik.tsv, sorts each topic easiest first and writes tools/topics/topics.json (only when there are no failures).

FAIL  a word that is not in the dictionary (exact spelling), or that is not written in Hangul.
      Use the dictionary's spelling (it writes some compounds with a space: 휴대 전화) or pick another word.
WARN  a word twice in one topic, a word in more than 3 topics, a topic with fewer than 12 or more than 28 words,
      a meaning over 30 characters or 4 words, a word with two different meanings in two topics,
      a spelling the dictionary says in two ways when the meaning does not tell which one is meant.

    python -X utf8 tools/topics/topics_ko.py --levels      also list each topic's words by level
    python -X utf8 tools/topics/topics_ko.py --find 휴대전화 눈   show the dictionary's lines for some words

A word is written in Hangul in its dictionary form: verbs and adjectives end in 다 (먹다, 예쁘다), nouns are bare.
No pronunciation is typed here: it comes from the dictionary ('' when the word is said as it is spelled).
The meaning is short, lower case, verbs as "to eat". Standard Seoul Korean, no romanization, no Hanja.
"""
import json, pathlib, re, sys
from collections import Counter

sys.stdout.reconfigure(encoding='utf-8')
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent / 'topics.json'
COLOURS = ['#7A3FE0', '#E0559B', '#3E8E7E', '#C98A2B', '#4A6FD0']
MIN_WORDS, MAX_WORDS, MAX_MEANING, MAX_MEANING_WORDS, MAX_TOPICS_PER_WORD = 12, 28, 30, 4, 3
SMALL_WORDS = set('to a an the of or and in on at for by be is as one s e g etc with from'.split())

# group, key, Korean title, English title, emblem (one Hangul block), words as "word = meaning" split by | or new lines
TOPICS = [
 # ───────────────────────────── Everyday ─────────────────────────────
 ('Everyday', 'colours', '색깔', 'Colours', '색', """
  색깔 = colour | 색 = colour | 빨간색 = red | 파란색 = blue | 노란색 = yellow | 하얀색 = white | 흰색 = white
  검은색 = black | 까만색 = black | 초록색 = green | 녹색 = green | 주황색 = orange | 보라색 = purple
  분홍색 = pink | 갈색 = brown | 회색 = grey | 하늘색 = sky blue | 금색 = gold | 은색 = silver
  빨갛다 = red (adjective) | 파랗다 = blue (adjective) | 노랗다 = yellow (adjective) | 하얗다 = white (adjective)
  까맣다 = black (adjective) | 푸르다 = blue; green | 밝다 = bright | 어둡다 = dark | 진하다 = deep; strong"""),
 ('Everyday', 'weather', '날씨', 'Weather', '비', """
  날씨 = weather | 비 = rain | 눈 = snow | 바람 = wind | 구름 = cloud | 하늘 = sky | 해 = sun
  맑다 = clear; sunny | 흐리다 = cloudy | 덥다 = hot (weather) | 춥다 = cold (weather) | 따뜻하다 = warm
  시원하다 = cool; refreshing | 쌀쌀하다 = chilly | 불다 = to blow | 그치다 = to stop (rain, snow)
  우산 = umbrella | 태풍 = typhoon | 장마 = rainy season | 소나기 = rain shower | 천둥 = thunder
  번개 = lightning | 안개 = fog | 무지개 = rainbow | 일기 예보 = weather forecast | 기온 = temperature
  영하 = below zero | 햇빛 = sunlight"""),
 ('Everyday', 'time', '시간', 'Time', '때', """
  시간 = time; hour | 지금 = now | 오늘 = today | 내일 = tomorrow | 어제 = yesterday | 모레 = day after tomorrow
  그저께 = day before yesterday | 아침 = morning; breakfast | 점심 = lunch; midday | 저녁 = evening; dinner
  낮 = daytime | 밤 = night | 새벽 = dawn | 오전 = morning; a.m. | 오후 = afternoon; p.m. | 매일 = every day
  주말 = weekend | 지난주 = last week | 올해 = this year | 내년 = next year | 작년 = last year | 언제 = when
  시계 = clock; watch | 요즘 = these days | 나중 = later | 아까 = a while ago | 이따가 = a little later
  옛날 = long ago"""),
 ('Everyday', 'calendar', '요일과 달', 'Days and months', '달', """
  월요일 = Monday | 화요일 = Tuesday | 수요일 = Wednesday | 목요일 = Thursday | 금요일 = Friday
  토요일 = Saturday | 일요일 = Sunday | 일월 = January | 이월 = February | 삼월 = March | 사월 = April
  오월 = May | 유월 = June | 칠월 = July | 팔월 = August | 구월 = September | 시월 = October
  십일월 = November | 십이월 = December | 요일 = day of the week | 날짜 = date | 달력 = calendar
  생일 = birthday | 평일 = weekday | 휴일 = holiday; day off | 공휴일 = public holiday
  며칠 = what date; several days | 달 = month; moon"""),
 ('Everyday', 'numbers', '숫자', 'Numbers', '수', """
  하나 = one (native) | 둘 = two (native) | 셋 = three (native) | 넷 = four (native) | 다섯 = five (native)
  여섯 = six (native) | 일곱 = seven (native) | 여덟 = eight (native) | 아홉 = nine (native) | 열 = ten (native)
  스물 = twenty (native) | 일 = one | 이 = two | 삼 = three | 사 = four | 오 = five | 육 = six | 칠 = seven
  팔 = eight | 구 = nine | 십 = ten | 백 = hundred | 천 = thousand | 만 = ten thousand | 억 = hundred million
  영 = zero | 숫자 = number; figure | 번호 = number (phone, room)"""),
 ('Everyday', 'counters', '세는 말', 'Counters', '몇', """
  개 = things (counter) | 명 = people (counter) | 분 = minute; person (honorific) | 마리 = animals (counter)
  권 = books (counter) | 잔 = cups, glasses (counter) | 병 = bottles (counter) | 장 = flat things (counter)
  대 = machines, cars (counter) | 켤레 = pairs of shoes (counter) | 송이 = flowers, bunches (counter)
  그루 = trees (counter) | 살 = years old | 시 = o'clock | 초 = second (time) | 원 = won (Korean money)
  번 = times; number | 층 = floor; storey | 번째 = -th (first, second) | 인분 = portions (counter)
  개월 = months (counter) | 주일 = week | 년 = year | 몇 = how many | 세다 = to count | 쌍 = pair; couple
  편 = films, poems (counter) | 채 = houses (counter)"""),
 ('Everyday', 'family', '가족', 'Family', '가', """
  가족 = family | 아버지 = father | 어머니 = mother | 아빠 = dad | 엄마 = mum | 부모님 = parents
  형 = older brother (male speaker) | 누나 = older sister (male speaker) | 오빠 = older brother (female speaker)
  언니 = older sister (female speaker) | 동생 = younger sibling | 남동생 = younger brother
  여동생 = younger sister | 할아버지 = grandfather | 할머니 = grandmother | 남편 = husband | 아내 = wife
  아들 = son | 딸 = daughter | 아이 = child | 아기 = baby | 형제 = brothers; siblings | 자매 = sisters
  친척 = relative | 삼촌 = uncle | 이모 = aunt (mother's side) | 고모 = aunt (father's side) | 사촌 = cousin"""),
 ('Everyday', 'body', '몸', 'Body', '몸', """
  몸 = body | 머리 = head; hair | 얼굴 = face | 눈 = eye | 귀 = ear | 코 = nose | 입 = mouth | 이 = tooth
  머리카락 = hair (strand) | 목 = neck; throat | 어깨 = shoulder | 팔 = arm | 손 = hand | 손가락 = finger
  가슴 = chest | 배 = belly; stomach | 등 = back | 허리 = waist; lower back | 다리 = leg | 발 = foot
  무릎 = knee | 발가락 = toe | 심장 = heart | 뼈 = bone | 피 = blood | 피부 = skin | 목소리 = voice
  입술 = lips"""),
 ('Everyday', 'clothes', '옷', 'Clothes', '옷', """
  옷 = clothes | 입다 = to wear; to put on | 벗다 = to take off | 신다 = to put on (shoes, socks)
  신발 = shoes | 구두 = dress shoes | 운동화 = trainers; sneakers | 양말 = socks | 모자 = hat; cap
  바지 = trousers | 치마 = skirt | 청바지 = jeans | 반바지 = shorts | 티셔츠 = T-shirt
  스웨터 = sweater | 코트 = coat | 원피스 = dress | 양복 = suit | 속옷 = underwear | 안경 = glasses
  장갑 = gloves | 목도리 = scarf (winter) | 반지 = ring | 목걸이 = necklace | 가방 = bag
  블라우스 = blouse | 갈아입다 = to change clothes | 어울리다 = to suit; to match"""),
 ('Everyday', 'home', '집', 'Home', '집', """
  집 = house; home | 방 = room | 거실 = living room | 부엌 = kitchen | 침실 = bedroom
  화장실 = toilet; bathroom | 욕실 = bathroom | 현관 = entrance; front door | 마당 = yard | 창문 = window
  문 = door | 벽 = wall | 바닥 = floor | 천장 = ceiling | 지붕 = roof | 계단 = stairs | 책상 = desk
  의자 = chair | 침대 = bed | 소파 = sofa | 옷장 = wardrobe | 냉장고 = refrigerator
  세탁기 = washing machine | 에어컨 = air conditioner | 거울 = mirror | 열쇠 = key | 가구 = furniture
  이불 = blanket; duvet"""),
 ('Everyday', 'feelings', '감정', 'Feelings', '맘', """
  기분 = mood; feeling | 마음 = heart; mind | 감정 = emotion | 기쁘다 = glad; happy
  즐겁다 = enjoyable; pleasant | 슬프다 = sad | 외롭다 = lonely | 무섭다 = scary; scared
  부끄럽다 = embarrassed; shy | 행복하다 = happy | 화나다 = to get angry | 웃다 = to laugh; to smile
  울다 = to cry | 놀라다 = to be surprised | 걱정 = worry | 긴장 = nervousness; tension
  좋아하다 = to like | 싫어하다 = to dislike | 사랑하다 = to love | 그립다 = to miss; to long for
  반갑다 = glad (to meet) | 부럽다 = envious | 불안하다 = anxious; uneasy | 속상하다 = upset
  우울하다 = depressed; gloomy | 짜증 = irritation; annoyance | 신나다 = to be excited | 느끼다 = to feel"""),
 ('Everyday', 'health', '건강과 병', 'Health and illness', '약', """
  병 = illness | 건강 = health | 병원 = hospital | 의사 = doctor | 간호사 = nurse | 약 = medicine
  약국 = pharmacy | 감기 = a cold | 기침 = cough | 콧물 = runny nose | 두통 = headache
  아프다 = sick; painful | 다치다 = to get hurt | 낫다 = to get better | 걸리다 = to catch (an illness)
  입원 = going into hospital | 퇴원 = leaving hospital | 수술 = surgery | 주사 = injection
  환자 = patient | 치과 = dental clinic | 증상 = symptom | 상처 = wound; injury | 독감 = flu
  몸살 = body aches (from fatigue) | 배탈 = upset stomach | 치료 = treatment | 응급실 = emergency room"""),
 ('Everyday', 'shopping', '쇼핑', 'Shopping', '돈', """
  쇼핑 = shopping | 사다 = to buy | 팔다 = to sell | 가게 = shop | 돈 = money | 값 = price | 가격 = price
  비싸다 = expensive | 싸다 = cheap | 내다 = to pay; to hand in | 계산하다 = to pay; to calculate
  지갑 = wallet | 현금 = cash | 카드 = card | 무료 = free of charge | 할인 = discount | 영수증 = receipt
  점원 = shop assistant | 손님 = customer; guest | 물건 = thing; goods | 상품 = goods; product
  봉투 = bag; envelope | 고르다 = to choose | 교환 = exchange | 환불 = refund | 시장 = market
  백화점 = department store | 깎다 = to cut (a price); to peel"""),

 # ───────────────────────────── Food and drink ─────────────────────────────
 ('Food and drink', 'food', '음식', 'Food basics', '밥', """
  음식 = food | 밥 = cooked rice; meal | 식사 = meal | 고기 = meat | 생선 = fish (as food) | 계란 = egg
  달걀 = egg | 쌀 = rice (uncooked) | 빵 = bread | 소고기 = beef | 돼지고기 = pork | 닭고기 = chicken (meat)
  소금 = salt | 설탕 = sugar | 간장 = soy sauce | 된장 = soybean paste | 고추장 = red chilli paste
  기름 = oil | 두부 = tofu | 과자 = snacks; biscuits | 도시락 = packed lunch | 먹다 = to eat
  맛있다 = delicious | 국 = soup | 반찬 = side dish | 국수 = noodles | 밀가루 = flour | 간식 = snack"""),
 ('Food and drink', 'fruit', '과일', 'Fruit', '감', """
  과일 = fruit | 사과 = apple | 배 = pear | 귤 = mandarin orange | 복숭아 = peach | 감 = persimmon
  딸기 = strawberry | 포도 = grapes | 수박 = watermelon | 참외 = Korean melon | 바나나 = banana
  멜론 = melon | 레몬 = lemon | 열매 = fruit (of a plant) | 키위 = kiwi | 파인애플 = pineapple | 망고 = mango
  자두 = plum | 살구 = apricot | 유자 = yuja (citrus fruit) | 오렌지 = orange | 대추 = jujube (Korean date)
  씨 = seed | 껍질 = peel; skin | 달다 = sweet | 시다 = sour | 익다 = to ripen; to be cooked
  과수원 = orchard"""),
 ('Food and drink', 'veg', '채소', 'Vegetables', '무', """
  채소 = vegetables | 야채 = vegetables | 배추 = napa cabbage | 무 = Korean radish | 당근 = carrot
  양파 = onion | 감자 = potato | 고구마 = sweet potato | 가지 = aubergine; eggplant | 오이 = cucumber
  호박 = pumpkin; courgette | 파 = spring onion | 마늘 = garlic | 생강 = ginger | 버섯 = mushroom
  시금치 = spinach | 콩 = beans | 콩나물 = bean sprouts | 고추 = chilli pepper | 상추 = lettuce
  깻잎 = perilla leaf | 양배추 = cabbage | 브로콜리 = broccoli | 옥수수 = corn | 부추 = garlic chives
  토마토 = tomato | 나물 = seasoned greens | 밭 = field (for crops)"""),
 ('Food and drink', 'drinks', '음료', 'Drinks', '물', """
  음료 = drink; beverage | 음료수 = soft drink; beverage | 마시다 = to drink | 물 = water | 차 = tea
  우유 = milk | 커피 = coffee | 녹차 = green tea | 홍차 = black tea | 보리차 = barley tea
  술 = alcohol | 맥주 = beer | 소주 = soju | 막걸리 = makgeolli (rice wine) | 콜라 = cola
  사이다 = lemon-lime soda | 얼음 = ice | 건배 = cheers; a toast | 취하다 = to get drunk
  차갑다 = cold (to the touch) | 뜨겁다 = hot (to the touch) | 컵 = cup | 와인 = wine
  자판기 = vending machine | 생수 = bottled water | 주스 = juice | 빨대 = drinking straw
  목마르다 = thirsty"""),
 ('Food and drink', 'restaurant', '식당에서', 'At the restaurant', '식', """
  식당 = restaurant | 음식점 = restaurant | 메뉴 = menu | 주문 = order | 주문하다 = to order
  시키다 = to order (food) | 예약 = reservation | 자리 = seat; place | 종업원 = waiter; staff
  숟가락 = spoon | 젓가락 = chopsticks | 수저 = spoon and chopsticks | 접시 = plate | 그릇 = bowl; dish
  계산서 = bill; check | 포장 = wrapping; takeaway | 배달 = delivery | 맛집 = popular restaurant
  물수건 = wet towel | 한식 = Korean food | 일식 = Japanese food | 분식 = flour-based snack food
  단골 = regular customer | 후식 = dessert | 술집 = bar; pub | 식탁 = dining table | 맛 = taste; flavour
  메뉴판 = menu (board, card)"""),
 ('Food and drink', 'kfood', '한국 음식', 'Korean food', '떡', """
  김치 = kimchi | 비빔밥 = bibimbap (mixed rice) | 불고기 = bulgogi (marinated beef)
  떡볶이 = tteokbokki (spicy rice cakes) | 김밥 = gimbap (seaweed rice roll) | 삼겹살 = pork belly (grilled)
  갈비 = galbi (ribs) | 냉면 = cold noodles | 된장찌개 = soybean paste stew | 김치찌개 = kimchi stew
  순두부찌개 = soft tofu stew | 삼계탕 = ginseng chicken soup | 설렁탕 = ox bone soup
  미역국 = seaweed soup | 떡국 = rice cake soup | 떡 = rice cake | 잡채 = japchae (glass noodles)
  만두 = dumplings | 파전 = spring onion pancake | 김 = dried seaweed; laver | 라면 = instant noodles; ramyeon
  순대 = sundae (blood sausage) | 칼국수 = knife-cut noodle soup | 자장면 = black bean noodles
  죽 = rice porridge | 찌개 = stew | 깍두기 = cubed radish kimchi | 팥빙수 = red bean shaved ice"""),
 ('Food and drink', 'cooking', '요리와 맛', 'Cooking and taste', '맛', """
  요리 = cooking; dish | 요리하다 = to cook | 만들다 = to make | 썰다 = to slice; to chop | 자르다 = to cut
  굽다 = to grill; to bake | 끓이다 = to boil | 볶다 = to stir-fry | 튀기다 = to deep-fry | 찌다 = to steam
  삶다 = to boil (eggs, noodles) | 섞다 = to mix | 비비다 = to mix (rice); to rub | 데우다 = to heat up
  넣다 = to put in | 맛 = taste; flavour | 달다 = sweet | 맵다 = spicy; hot | 시다 = sour | 짜다 = salty
  싱겁다 = bland | 고소하다 = nutty; savoury | 느끼하다 = greasy | 칼 = knife | 도마 = chopping board
  냄비 = pot; saucepan | 재료 = ingredients | 양념 = seasoning; marinade"""),

 # ───────────────────────────── People and work ─────────────────────────────
 ('People and work', 'people', '사람', 'People', '나', """
  사람 = person | 남자 = man | 여자 = woman | 아이 = child | 어른 = adult | 친구 = friend | 나 = I; me
  저 = I; me (humble) | 우리 = we; our | 너 = you (casual) | 당신 = you | 누구 = who | 여러분 = everyone
  자기 = oneself | 이름 = name | 나이 = age | 어린이 = child | 청소년 = teenager; youth
  젊은이 = young person | 노인 = elderly person | 남 = other people | 이웃 = neighbour
  남성 = man; male | 여성 = woman; female | 아저씨 = middle-aged man; mister
  아주머니 = middle-aged woman | 아가씨 = young lady; miss | 인간 = human"""),
 ('People and work', 'jobs', '직업', 'Jobs', '일', """
  직업 = occupation; job | 일하다 = to work | 회사원 = office worker | 공무원 = civil servant
  의사 = doctor | 간호사 = nurse | 선생님 = teacher | 교수 = professor | 경찰 = police
  소방관 = firefighter | 변호사 = lawyer | 운전기사 = driver | 요리사 = cook; chef | 가수 = singer
  배우 = actor | 작가 = writer | 화가 = painter | 기자 = reporter | 농부 = farmer | 어부 = fisherman
  미용사 = hairdresser | 정치인 = politician | 사장 = company president | 과학자 = scientist
  선수 = player; athlete | 군인 = soldier | 은행원 = bank clerk | 아르바이트 = part-time job"""),
 ('People and work', 'school', '학교', 'School', '학', """
  학교 = school | 학생 = student | 선생님 = teacher | 교실 = classroom | 수업 = class; lesson
  숙제 = homework | 공부 = study | 시험 = exam | 초등학교 = primary school | 중학교 = middle school
  고등학교 = high school | 대학교 = university | 유치원 = kindergarten | 교과서 = textbook
  연필 = pencil | 볼펜 = ballpoint pen | 지우개 = eraser | 공책 = notebook | 칠판 = blackboard
  도서관 = library | 질문 = question | 대답 = answer; reply | 성적 = grades; results | 졸업 = graduation
  입학 = entering a school | 유학 = studying abroad | 방학 = school holiday | 학원 = private academy; cram school"""),
 ('People and work', 'office', '회사에서', 'At the office', '회', """
  회사 = company | 회의 = meeting | 상사 = boss; superior | 동료 = colleague | 직원 = employee; staff
  부장 = department head | 과장 = section chief | 신입 사원 = new employee | 야근 = night overtime
  출장 = business trip | 월급 = monthly salary | 명함 = business card | 서류 = documents
  자료 = materials; data | 사무실 = office | 면접 = interview | 취직 = getting a job
  퇴직 = retirement; resignation | 출근 = going to work | 퇴근 = leaving work | 휴가 = holiday; leave
  마감 = deadline; closing | 보고 = report | 담당 = being in charge | 직장 = workplace
  회식 = staff dinner | 업무 = work; duties | 승진 = promotion"""),

 # ───────────────────────────── Places and travel ─────────────────────────────
 ('Places and travel', 'city', '도시에서', 'In the city', '길', """
  도시 = city | 시내 = downtown | 길 = road; way | 거리 = street | 은행 = bank | 우체국 = post office
  공원 = park | 영화관 = cinema | 극장 = theatre; cinema | 미술관 = art museum | 박물관 = museum
  경찰서 = police station | 시청 = city hall | 사거리 = crossroads; intersection | 신호등 = traffic light
  횡단보도 = pedestrian crossing | 건물 = building | 주차장 = car park | 공장 = factory
  시골 = countryside | 동네 = neighbourhood | 동물원 = zoo | 미용실 = hair salon | 서점 = bookshop
  빵집 = bakery | 슈퍼마켓 = supermarket | 노래방 = karaoke room | 찜질방 = Korean sauna (jjimjilbang)"""),
 ('Places and travel', 'transport', '교통', 'Transport', '차', """
  교통 = traffic; transport | 자동차 = car | 기차 = train | 지하철 = subway; underground
  자전거 = bicycle | 비행기 = aeroplane | 택시 = taxi | 버스 = bus | 시외버스 = intercity bus
  버스 정류장 = bus stop | 오토바이 = motorbike | 타다 = to get on; to ride | 내리다 = to get off
  갈아타다 = to change (bus, train) | 운전 = driving | 도로 = road | 고속 도로 = motorway; expressway
  교통사고 = traffic accident | 사고 = accident | 요금 = fare; fee | 운전면허 = driving licence
  주차 = parking | 교통 카드 = transport card | 공항 = airport | 표 = ticket | 좌석 = seat
  막히다 = to be blocked; jammed | 승객 = passenger"""),
 ('Places and travel', 'directions', '방향과 위치', 'Directions and positions', '앞', """
  오른쪽 = right | 왼쪽 = left | 위 = above; top | 아래 = below; under | 앞 = front | 뒤 = behind; back
  안 = inside | 밖 = outside | 옆 = side; beside | 사이 = between | 가운데 = middle; centre
  근처 = nearby | 멀다 = far | 가깝다 = near; close | 동쪽 = east | 서쪽 = west | 남쪽 = south
  북쪽 = north | 건너편 = opposite side | 똑바로 = straight | 돌다 = to turn; to go round
  건너다 = to cross | 방향 = direction | 장소 = place | 지도 = map | 여기 = here | 거기 = there
  저기 = over there"""),
 ('Places and travel', 'travel', '여행', 'Travel', '짐', """
  여행 = trip; travel | 관광 = sightseeing | 해외 = overseas | 해외여행 = overseas trip | 짐 = luggage; load
  숙소 = lodging | 묵다 = to stay (overnight) | 출발 = departure | 도착 = arrival
  안내 = guidance; information | 기념품 = souvenir | 사진 = photograph | 찍다 = to take (a photo)
  경치 = scenery | 관광지 = tourist spot | 관광객 = tourist | 환전 = money exchange
  입국 = entering a country | 항공권 = plane ticket | 왕복 = round trip | 편도 = one way
  여권 = passport | 호텔 = hotel | 일정 = schedule; itinerary | 배낭 = backpack
  구경 = sightseeing; looking around | 여행사 = travel agency | 떠나다 = to leave"""),
 ('Places and travel', 'nature', '자연', 'Nature', '산', """
  자연 = nature | 산 = mountain | 강 = river | 바다 = sea | 호수 = lake | 연못 = pond | 숲 = forest
  섬 = island | 별 = star | 달 = month; moon | 해 = sun | 하늘 = sky | 땅 = ground; land | 돌 = stone
  바위 = rock | 모래 = sand | 흙 = soil; earth | 파도 = wave | 폭포 = waterfall | 계곡 = valley
  언덕 = hill | 바닷가 = beach; seaside | 사막 = desert | 화산 = volcano | 지구 = the Earth
  우주 = universe; space | 공기 = air | 지진 = earthquake"""),
 ('Places and travel', 'countries', '나라와 언어', 'Countries and languages', '한', """
  나라 = country | 한국 = Korea | 북한 = North Korea | 중국 = China | 일본 = Japan
  미국 = America; the USA | 영국 = Britain; the UK | 프랑스 = France | 독일 = Germany | 러시아 = Russia
  베트남 = Vietnam | 태국 = Thailand | 호주 = Australia | 외국 = foreign country | 외국인 = foreigner
  한국인 = Korean person | 한국어 = Korean (language) | 영어 = English (language)
  중국어 = Chinese (language) | 일본어 = Japanese (language) | 외국어 = foreign language
  언어 = language | 세계 = world | 이탈리아 = Italy | 유럽 = Europe | 국적 = nationality
  고향 = hometown | 캐나다 = Canada"""),

 # ───────────────────────────── Verbs ─────────────────────────────
 ('Verbs', 'verbs', '매일 쓰는 동사', 'Everyday verbs', '먹', """
  하다 = to do | 먹다 = to eat | 마시다 = to drink | 보다 = to see; to watch | 듣다 = to listen; to hear
  읽다 = to read | 쓰다 = to write; to use | 자다 = to sleep | 일어나다 = to get up | 씻다 = to wash
  쉬다 = to rest | 놀다 = to play; to hang out | 기다리다 = to wait | 만나다 = to meet
  가지다 = to have; to hold | 서다 = to stand | 앉다 = to sit | 닦다 = to wipe; to brush
  알다 = to know | 모르다 = to not know | 있다 = to be; to have | 없다 = to not be; not have
  놓다 = to put; to let go | 찾다 = to look for; to find | 살다 = to live | 배우다 = to learn
  눕다 = to lie down | 끝나다 = to end"""),
 ('Verbs', 'move', '이동 동사', 'Movement', '발', """
  가다 = to go | 오다 = to come | 돌아가다 = to go back | 돌아오다 = to come back | 걷다 = to walk
  뛰다 = to run; to jump | 달리다 = to run | 나가다 = to go out | 나오다 = to come out
  들어가다 = to go in | 들어오다 = to come in | 올라가다 = to go up | 내려가다 = to go down
  오르다 = to climb; to rise | 날다 = to fly | 움직이다 = to move | 지나가다 = to pass by
  도착하다 = to arrive | 출발하다 = to depart | 떠나다 = to leave | 도망가다 = to run away
  따라가다 = to follow | 넘어지다 = to fall over | 미끄러지다 = to slip | 다니다 = to go regularly; attend
  들르다 = to drop by | 옮기다 = to move (something) | 이사하다 = to move house"""),
 ('Verbs', 'think', '생각하기와 말하기', 'Thinking and speaking', '말', """
  말하다 = to speak; to say | 이야기하다 = to talk; to tell | 생각하다 = to think
  기억하다 = to remember | 외우다 = to memorise | 잊다 = to forget | 믿다 = to believe | 묻다 = to ask
  물어보다 = to ask; to inquire | 대답하다 = to answer | 전하다 = to convey; to tell
  고민하다 = to worry; to agonise | 의심하다 = to doubt | 바라다 = to wish; to hope | 빌다 = to pray; to beg
  외치다 = to shout | 떠들다 = to make noise; to chatter | 칭찬하다 = to praise | 혼내다 = to scold
  사과하다 = to apologise | 거절하다 = to refuse | 깨닫다 = to realise | 인정하다 = to admit; to recognise
  이해하다 = to understand | 부르다 = to call; to sing | 부탁하다 = to ask a favour
  거짓말하다 = to lie | 알리다 = to inform"""),
 ('Verbs', 'give', '주고받기', 'Giving and receiving', '주', """
  주다 = to give | 받다 = to receive | 드리다 = to give (humble) | 빌리다 = to borrow
  빌려주다 = to lend | 돌려주다 = to give back | 건네다 = to hand over | 보내다 = to send
  부치다 = to send (by post) | 전달하다 = to deliver; to pass on | 맡기다 = to leave (with someone)
  맡다 = to take charge of | 나누다 = to divide; to share | 선물 = gift; present | 선물하다 = to give a gift
  바꾸다 = to change; to exchange | 갚다 = to pay back | 얻다 = to get; to obtain
  가져오다 = to bring | 가져가다 = to take (away) | 주고받다 = to give and take
  받아들이다 = to accept | 물려주다 = to hand down | 제공하다 = to provide | 돕다 = to help
  도와주다 = to help (someone) | 양보하다 = to give way; to yield | 기부 = donation"""),
 ('Verbs', 'hada', '하다 동사', 'Hada verbs', '하', """
  공부하다 = to study | 운동하다 = to exercise | 청소하다 = to clean | 빨래하다 = to do the laundry
  요리하다 = to cook | 전화하다 = to phone | 산책하다 = to take a walk | 쇼핑하다 = to go shopping
  샤워하다 = to take a shower | 세수하다 = to wash one's face | 숙제하다 = to do homework
  노래하다 = to sing | 연습하다 = to practise | 준비하다 = to prepare | 시작하다 = to start
  결혼하다 = to marry | 소개하다 = to introduce | 설명하다 = to explain | 연락하다 = to contact
  약속하다 = to promise | 초대하다 = to invite | 축하하다 = to congratulate | 조심하다 = to be careful
  이용하다 = to use | 확인하다 = to check; to confirm | 취소하다 = to cancel | 인사하다 = to greet
  노력하다 = to make an effort"""),
 ('Verbs', 'pairs', '반대말 동사', 'Verb pairs', '열', """
  열다 = to open | 닫다 = to close | 켜다 = to turn on | 끄다 = to turn off | 넣다 = to put in
  꺼내다 = to take out | 밀다 = to push | 당기다 = to pull | 이기다 = to win | 지다 = to lose
  늘다 = to increase | 줄다 = to decrease | 찾다 = to look for; to find | 잃어버리다 = to lose (something)
  태어나다 = to be born | 죽다 = to die | 붙이다 = to stick; to attach | 떼다 = to take off; to detach
  묶다 = to tie | 풀다 = to untie; to solve | 채우다 = to fill | 비우다 = to empty | 높이다 = to raise; to heighten
  낮추다 = to lower | 성공하다 = to succeed | 실패하다 = to fail | 만나다 = to meet
  헤어지다 = to part; to break up"""),

 # ───────────────────────────── Describing ─────────────────────────────
 ('Describing', 'adjectives', '형용사', 'Adjectives', '큰', """
  좋다 = good; nice | 나쁘다 = bad | 예쁘다 = pretty | 귀엽다 = cute | 아름답다 = beautiful
  멋있다 = cool; stylish | 재미있다 = interesting; fun | 재미없다 = boring | 맛있다 = delicious
  새롭다 = new | 젊다 = young | 유명하다 = famous | 중요하다 = important | 필요하다 = necessary
  특별하다 = special | 이상하다 = strange | 같다 = same; alike | 다르다 = different | 비슷하다 = similar
  간단하다 = simple | 편리하다 = convenient | 충분하다 = enough | 부족하다 = lacking; not enough
  가능하다 = possible | 훌륭하다 = excellent | 대단하다 = great; amazing | 다양하다 = various
  정확하다 = accurate; exact"""),
 ('Describing', 'states', '느낌과 상태', 'Feelings and states', '힘', """
  피곤하다 = tired | 배고프다 = hungry | 배부르다 = full (after eating) | 목마르다 = thirsty
  졸리다 = sleepy | 아프다 = sick; painful | 건강하다 = healthy | 힘들다 = hard; tiring
  괜찮다 = all right; OK | 편하다 = comfortable; easy | 불편하다 = uncomfortable; inconvenient
  심심하다 = bored | 지루하다 = boring; tedious | 바쁘다 = busy | 한가하다 = free; not busy
  급하다 = urgent; hasty | 복잡하다 = crowded; complicated | 익숙하다 = familiar; used to
  낯설다 = unfamiliar | 어색하다 = awkward | 답답하다 = stuffy; frustrated | 정신없다 = hectic; frantic
  어지럽다 = dizzy | 가렵다 = itchy | 궁금하다 = curious | 귀찮다 = bothersome; a hassle
  아쉽다 = regrettable; a pity | 지치다 = to be worn out"""),
 ('Describing', 'opposites', '반대말', 'Opposites', '반', """
  크다 = big | 작다 = small | 많다 = many; much | 적다 = few; little | 길다 = long | 짧다 = short
  높다 = high; tall | 낮다 = low | 무겁다 = heavy | 가볍다 = light (not heavy) | 빠르다 = fast
  느리다 = slow | 넓다 = wide; spacious | 좁다 = narrow; cramped | 두껍다 = thick | 얇다 = thin
  깊다 = deep | 얕다 = shallow | 강하다 = strong | 약하다 = weak | 쉽다 = easy | 어렵다 = difficult
  깨끗하다 = clean | 더럽다 = dirty | 조용하다 = quiet | 시끄럽다 = noisy | 안전하다 = safe
  위험하다 = dangerous"""),
 ('Describing', 'adverbs', '부사', 'Adverbs', '잘', """
  아주 = very | 너무 = too; so | 정말 = really | 조금 = a little | 많이 = a lot; much | 더 = more
  잘 = well | 자주 = often | 가끔 = sometimes | 항상 = always | 전혀 = not at all
  별로 = not very; not much | 아직 = still; not yet | 벌써 = already | 천천히 = slowly | 빨리 = quickly
  같이 = together | 아마 = probably | 꼭 = without fail; surely | 특히 = especially
  갑자기 = suddenly | 거의 = almost | 꽤 = quite; fairly | 가장 = most | 모두 = all; everyone
  다시 = again | 먼저 = first; ahead | 곧 = soon"""),
 ('Describing', 'character', '성격', 'Personality', '성', """
  성격 = personality | 착하다 = kind; good-natured | 친절하다 = kind; friendly
  성실하다 = sincere; diligent | 엄격하다 = strict | 솔직하다 = frank; honest | 얌전하다 = well-behaved; gentle
  똑똑하다 = smart | 용기 = courage | 소심하다 = timid | 내성적 = introverted | 활발하다 = lively; active
  명랑하다 = cheerful | 적극적 = active; proactive | 소극적 = passive | 이기적 = selfish
  차분하다 = calm | 겸손하다 = modest; humble | 게으르다 = lazy | 부지런하다 = hard-working; diligent
  꼼꼼하다 = meticulous | 신중하다 = careful; cautious | 다정하다 = affectionate; warm
  수줍다 = shy | 긍정적 = positive | 부정적 = negative | 장점 = strong point | 단점 = weak point"""),

 # ───────────────────────────── Korea ─────────────────────────────
 ('Korea', 'seasons', '계절과 명절', 'Seasons and holidays', '설', """
  계절 = season | 봄 = spring | 여름 = summer | 가을 = autumn | 겨울 = winter | 사계절 = four seasons
  명절 = traditional holiday | 설날 = Seollal (Lunar New Year) | 추석 = Chuseok (harvest festival)
  새해 = New Year | 세배 = New Year's bow | 세뱃돈 = New Year's gift money | 떡국 = rice cake soup
  송편 = songpyeon (Chuseok rice cake) | 차례 = holiday ancestral rite | 제사 = ancestral memorial rite
  성묘 = visiting ancestral graves | 한가위 = Hangawi (Chuseok) | 연휴 = long holiday
  단풍 = autumn leaves | 벚꽃 = cherry blossom | 축제 = festival | 불꽃놀이 = fireworks
  어린이날 = Children's Day | 어버이날 = Parents' Day | 한글날 = Hangul Day | 윷놀이 = yunnori (board game)
  김장 = kimchi-making for winter"""),
 ('Korea', 'culture', '한국 문화', 'Korean culture', '복', """
  전통 = tradition | 문화 = culture | 한복 = hanbok (Korean dress) | 한옥 = hanok (Korean house)
  한글 = Hangul (Korean alphabet) | 온돌 = ondol (heated floor) | 태권도 = taekwondo
  씨름 = ssireum (Korean wrestling) | 절 = Buddhist temple | 궁궐 = royal palace | 왕 = king
  조선 = Joseon (dynasty) | 불교 = Buddhism | 유교 = Confucianism | 예절 = etiquette; manners
  사물놀이 = samullori (percussion music) | 판소리 = pansori (sung story) | 탈춤 = mask dance
  아리랑 = Arirang (folk song) | 도자기 = pottery; ceramics | 서예 = calligraphy | 한지 = Korean paper
  효도 = filial piety | 태극기 = Korean flag | 무궁화 = rose of Sharon | 한류 = Korean Wave
  가야금 = gayageum (zither) | 돌잔치 = first-birthday party"""),
 ('Korea', 'subway', '지하철역에서', 'At the subway station', '역', """
  지하철 = subway; underground | 지하철역 = subway station | 역 = station | 호선 = line (subway)
  표 = ticket | 개찰구 = ticket gate | 승강장 = platform | 출구 = exit | 입구 = entrance
  환승 = transfer | 갈아타다 = to change (bus, train) | 노선도 = route map | 방향 = direction
  첫차 = first train or bus | 막차 = last train or bus | 급행 = express | 종점 = last stop
  엘리베이터 = lift; elevator | 계단 = stairs | 노약자석 = priority seat | 자리 = seat; place
  손잡이 = handle; strap | 요금 = fare; fee | 에스컬레이터 = escalator | 분실물 = lost property
  교통 카드 = transport card | 열차 = train | 놓치다 = to miss; to let slip"""),
 ('Korea', 'store', '편의점에서', 'At the convenience store', '편', """
  편의점 = convenience store | 계산대 = checkout; till | 봉투 = bag; envelope | 점원 = shop assistant
  데우다 = to heat up | 전자레인지 = microwave oven | 나무젓가락 = wooden chopsticks | 현금 = cash
  카드 = card | 영수증 = receipt | 컵라면 = cup noodles | 도시락 = packed lunch | 김밥 = gimbap (seaweed rice roll)
  과자 = snacks; biscuits | 음료수 = soft drink; beverage | 생수 = bottled water | 아이스크림 = ice cream
  껌 = chewing gum | 사탕 = sweets; candy | 휴지 = tissue; toilet paper | 담배 = cigarette; tobacco
  택배 = parcel delivery | 유통 기한 = expiry date | 냉동식품 = frozen food | 초콜릿 = chocolate
  동전 = coin | 지폐 = banknote | 즉석 = instant; on the spot"""),
 ('Korea', 'cafe', '카페에서', 'At the café', '잔', """
  커피 = coffee | 아메리카노 = americano | 카페라테 = caffè latte | 카푸치노 = cappuccino
  아이스커피 = iced coffee | 에스프레소 = espresso | 차 = tea | 녹차 = green tea | 아이스티 = iced tea
  코코아 = cocoa; hot chocolate | 쿠키 = cookie | 디저트 = dessert | 빙수 = shaved ice dessert
  카페 = café | 크림 = cream | 얼음 = ice | 케이크 = cake | 컵 = cup | 빨대 = drinking straw
  쿠폰 = coupon | 매장 = shop; store | 포장 = wrapping; takeaway | 창가 = by the window
  분위기 = atmosphere; mood | 라테 = latte | 주스 = juice | 원두 = coffee beans
  샌드위치 = sandwich"""),
 ('Korea', 'places', '한국의 지명', 'Places in Korea', '도', """
  서울 = Seoul | 부산 = Busan | 인천 = Incheon | 대구 = Daegu | 대전 = Daejeon | 광주 = Gwangju
  울산 = Ulsan | 제주도 = Jeju Island | 경주 = Gyeongju | 전주 = Jeonju | 경기도 = Gyeonggi Province
  강원도 = Gangwon Province | 충청도 = Chungcheong Province | 전라도 = Jeolla Province
  경상도 = Gyeongsang Province | 한강 = Han River | 한라산 = Mount Halla | 백두산 = Mount Baekdu
  설악산 = Mount Seorak | 독도 = Dokdo | 동해 = East Sea | 한반도 = Korean Peninsula
  수도권 = Seoul capital area | 지방 = region; provinces | 명동 = Myeongdong | 강남 = Gangnam
  경복궁 = Gyeongbok Palace | 전국 = the whole country"""),
 ('Korea', 'kpop', '케이팝과 드라마', 'K-pop and K-dramas', '춤', """
  가수 = singer | 노래 = song | 춤 = dance | 배우 = actor | 드라마 = drama; TV series | 팬 = fan
  아이돌 = idol | 그룹 = group | 멤버 = member | 연예인 = celebrity; entertainer | 스타 = star
  인기 = popularity | 공연 = performance; show | 무대 = stage | 앨범 = album | 가사 = lyrics
  방송 = broadcast | 영화 = film; movie | 주인공 = main character | 감독 = director; coach
  연기 = acting | 콘서트 = concert | 장면 = scene | 데뷔 = debut | 오디션 = audition
  케이팝 = K-pop | 춤추다 = to dance | 응원 = cheering; support"""),
 ('Korea', 'honorifics', '높임말', 'Polite and honorific words', '님', """
  높임말 = honorific language | 존댓말 = polite speech | 반말 = casual speech
  계시다 = to be; to stay (honorific) | 잡수시다 = to eat (honorific) | 주무시다 = to sleep (honorific)
  돌아가시다 = to pass away (honorific) | 편찮다 = unwell (honorific) | 드리다 = to give (humble)
  뵙다 = to see; to meet (humble) | 여쭙다 = to ask (humble) | 모시다 = to serve; to escort (humble)
  말씀 = words; speech (honorific) | 댁 = home (honorific) | 성함 = name (honorific)
  연세 = age (honorific) | 생신 = birthday (honorific) | 진지 = meal (honorific)
  분 = minute; person (honorific) | 저 = I; me (humble) | 저희 = we; our (humble)
  께서 = subject marker (honorific) | 께 = to (a person, honorific) | 님 = (honorific title ending)
  어르신 = elder (respectful) | 아버님 = father (honorific) | 어머님 = mother (honorific)
  죄송하다 = sorry (formal)"""),

 # ───────────────────────────── Exams and study ─────────────────────────────
 ('Exams and study', 'study', '한국어 공부', 'Studying Korean', '글', """
  한국어 = Korean (language) | 한글 = Hangul (Korean alphabet) | 글자 = letter; character
  자음 = consonant | 모음 = vowel | 받침 = final consonant | 단어 = word | 문장 = sentence
  문법 = grammar | 뜻 = meaning | 발음 = pronunciation | 읽기 = reading | 쓰기 = writing
  듣기 = listening | 말하기 = speaking | 받아쓰기 = dictation | 띄어쓰기 = word spacing
  맞춤법 = spelling rules | 사전 = dictionary | 회화 = conversation | 어휘 = vocabulary
  복습 = review; revision | 예습 = preparing (for class) | 연습 = practice | 한자 = Chinese characters
  외래어 = loanword | 표준어 = standard language | 사투리 = dialect"""),
 ('Exams and study', 'topik1', '토픽 1 첫 단어', 'TOPIK 1 starters', '첫', """
  이것 = this (thing) | 그것 = that (thing) | 저것 = that (thing over there) | 무엇 = what | 뭐 = what (casual)
  어디 = where | 누구 = who | 언제 = when | 왜 = why | 얼마 = how much | 몇 = how many | 어느 = which
  무슨 = what; what kind of | 어떤 = what kind of; which | 네 = yes | 아니요 = no | 그리고 = and
  그래서 = so; therefore | 하지만 = but; however | 그런데 = but; by the way | 책 = book | 것 = thing
  이야기 = story; talk | 문제 = problem; question | 다음 = next | 처음 = first; beginning | 끝 = end
  아니다 = to not be"""),
 ('Exams and study', 'topik2', '토픽 2 필수 단어', 'TOPIK 2 essentials', '둘', """
  습관 = habit | 규칙 = rule | 순서 = order; sequence | 중간 = middle | 반대 = opposite; opposition
  과거 = the past | 보통 = usually; ordinary | 평소 = ordinary times; usual | 나머지 = the rest
  덕분 = thanks to; favour | 제목 = title | 주소 = address | 신호 = signal | 안전 = safety
  금지 = prohibition; ban | 고민 = worry; trouble | 스트레스 = stress | 행복 = happiness
  불안 = anxiety | 성공 = success | 실패 = failure | 비교 = comparison | 고장 = breakdown; out of order
  길이 = length | 높이 = height | 무게 = weight | 온도 = temperature | 결심 = resolution; decision"""),
 ('Exams and study', 'topik3', '토픽 3 단어', 'TOPIK 3 words', '셋', """
  상태 = state; condition | 상황 = situation | 환경 = environment | 영향 = influence
  인상 = impression | 목표 = goal; target | 특징 = characteristic | 평균 = average
  조건 = condition; terms | 책임 = responsibility | 가치 = value | 효과 = effect | 변화 = change
  과정 = process; course | 기준 = standard; criterion | 수준 = level; standard | 원인 = cause
  입장 = position; stance | 역할 = role | 대상 = target; subject | 주제 = topic; theme
  발전 = development | 해결 = solution; settling | 판단 = judgement | 의견 = opinion
  경우 = case; situation | 차이 = difference | 정보 = information"""),
 ('Exams and study', 'topik34', '토픽 3-4 사회와 뉴스', 'TOPIK 3-4 society and news', '법', """
  사회 = society | 경제 = economy | 정치 = politics | 정부 = government | 대통령 = president
  장관 = minister | 국회 = National Assembly | 선거 = election | 투표 = voting | 법 = law
  기업 = company; enterprise | 예산 = budget | 세금 = tax | 계약 = contract | 물가 = prices (of goods)
  수요 = demand | 공급 = supply | 무역 = trade | 수출 = export | 수입 = import; income
  경쟁 = competition | 사건 = incident; case | 범죄 = crime | 재판 = trial | 피해 = damage; harm
  권리 = right | 제도 = system; institution | 정책 = policy"""),
 ('Exams and study', 'topik5', '토픽 5 경제와 뉴스', 'TOPIK 5 business and news', '업', """
  재정 = finances | 수익 = profit; earnings | 이윤 = profit | 주가 = stock price | 주주 = shareholder
  투자자 = investor | 본사 = headquarters | 경영진 = management; executives | 간부 = executive; manager
  급여 = pay; salary | 고용 = employment | 해고 = dismissal | 파업 = strike | 노조 = labour union
  협상 = negotiation | 인수 = takeover; acquisition | 합병 = merger | 파산 = bankruptcy
  실적 = results; performance | 규제 = regulation | 민간 = private sector | 복지 = welfare
  여론 = public opinion | 법안 = bill (proposed law) | 유권자 = voter | 검찰 = the prosecution
  용의자 = suspect | 소송 = lawsuit"""),
 ('Exams and study', 'topik6', '토픽 6 추상적인 말', 'TOPIK 6 abstract words', '뜻', """
  모순 = contradiction | 의의 = significance | 주관 = subjectivity | 직관 = intuition
  양상 = aspect; pattern | 속성 = attribute; property | 역설 = paradox | 추상적 = abstract
  본질적 = essential; intrinsic | 궁극 = the ultimate; finality | 초월 = transcendence
  숙명 = fate; destiny | 고뇌 = anguish | 딜레마 = dilemma | 타당하다 = valid; reasonable
  취지 = purpose; intent | 선입견 = preconception | 허상 = illusion; false image | 융합 = fusion
  소외 = alienation | 존엄성 = dignity | 규범 = norm | 은유 = metaphor | 추세 = trend
  국면 = phase; situation | 범주 = category | 척도 = measure; yardstick | 입증 = proof"""),

 # ───────────────────────────── Fun ─────────────────────────────
 ('Fun', 'animals', '동물', 'Animals', '개', """
  동물 = animal | 개 = dog | 고양이 = cat | 강아지 = puppy | 말 = horse | 소 = cow | 돼지 = pig | 양 = sheep
  원숭이 = monkey | 토끼 = rabbit | 곰 = bear | 여우 = fox | 사슴 = deer | 호랑이 = tiger
  코끼리 = elephant | 사자 = lion | 쥐 = mouse; rat | 뱀 = snake | 거북이 = turtle; tortoise
  개구리 = frog | 늑대 = wolf | 용 = dragon | 판다 = panda | 얼룩말 = zebra
  기르다 = to raise; to keep | 짖다 = to bark | 꼬리 = tail | 먹이 = feed; food (for animals)"""),
 ('Fun', 'creatures', '새, 벌레, 바다 동물', 'Birds, bugs and sea life', '새', """
  새 = bird | 벌레 = bug; worm | 곤충 = insect | 물고기 = fish | 닭 = chicken | 비둘기 = pigeon; dove
  까치 = magpie | 까마귀 = crow | 참새 = sparrow | 오리 = duck | 독수리 = eagle | 갈매기 = seagull
  나비 = butterfly | 벌 = bee | 모기 = mosquito | 파리 = fly | 매미 = cicada | 개미 = ant | 거미 = spider
  잠자리 = dragonfly | 고래 = whale | 상어 = shark | 새우 = prawn; shrimp | 조개 = clam; shellfish
  오징어 = squid | 문어 = octopus | 게 = crab | 날개 = wing"""),
 ('Fun', 'plants', '꽃과 나무', 'Flowers and trees', '꽃', """
  꽃 = flower | 나무 = tree | 풀 = grass | 잎 = leaf | 나뭇가지 = branch | 뿌리 = root | 씨앗 = seed
  싹 = sprout; bud | 벚꽃 = cherry blossom | 장미 = rose | 무궁화 = rose of Sharon | 진달래 = azalea
  개나리 = forsythia | 국화 = chrysanthemum | 해바라기 = sunflower | 민들레 = dandelion
  소나무 = pine tree | 대나무 = bamboo | 은행나무 = ginkgo tree | 단풍나무 = maple tree
  피다 = to bloom | 시들다 = to wither | 심다 = to plant | 가꾸다 = to grow; to tend
  꽃다발 = bouquet | 꽃잎 = petal | 식물 = plant | 화분 = flowerpot"""),
 ('Fun', 'sports', '운동과 스포츠', 'Sports', '공', """
  스포츠 = sport | 운동 = exercise; sport | 축구 = football; soccer | 야구 = baseball | 농구 = basketball
  배구 = volleyball | 탁구 = table tennis | 수영 = swimming | 태권도 = taekwondo | 테니스 = tennis
  스키 = skiing | 요가 = yoga | 마라톤 = marathon | 등산 = hiking; mountain climbing
  올림픽 = Olympics | 경기 = match; game | 선수 = player; athlete | 이기다 = to win | 지다 = to lose
  골프 = golf | 우승 = winning the championship | 배드민턴 = badminton | 던지다 = to throw
  공 = ball | 팀 = team | 응원 = cheering; support | 대회 = tournament; contest | 점수 = score; points"""),
 ('Fun', 'hobbies', '취미', 'Hobbies', '취', """
  취미 = hobby | 독서 = reading | 영화 = film; movie | 사진 = photograph | 그림 = picture; painting
  그리다 = to draw; to paint | 낚시 = fishing | 소설 = novel | 만화 = comics; cartoon | 바둑 = baduk (go)
  장기 = janggi (Korean chess) | 뜨개질 = knitting | 볼링 = bowling | 등산 = hiking; mountain climbing
  산책 = walk; stroll | 여행 = trip; travel | 요리 = cooking; dish | 게임 = game
  노래방 = karaoke room | 드라이브 = going for a drive | 수집 = collecting | 감상 = appreciation (of art)
  전시회 = exhibition | 연극 = play; theatre | 뮤지컬 = musical | 동호회 = hobby club
  여가 = leisure; free time | 즐기다 = to enjoy"""),
 ('Fun', 'music', '음악', 'Music', '곡', """
  음악 = music | 노래 = song | 부르다 = to call; to sing | 듣다 = to listen; to hear | 연주 = performance (music)
  연주하다 = to play (an instrument) | 악기 = musical instrument | 소리 = sound | 곡 = piece; tune
  가사 = lyrics | 가수 = singer | 작곡 = composing (music) | 작사 = writing lyrics | 합창 = chorus; choir
  악보 = sheet music; score | 피아노 = piano | 기타 = guitar | 드럼 = drums | 북 = drum
  가야금 = gayageum (zither) | 바이올린 = violin | 국악 = Korean traditional music
  가요 = pop song | 박수 = applause | 지휘자 = conductor | 콘서트 = concert | 재즈 = jazz
  녹음 = recording"""),
 ('Fun', 'tech', '컴퓨터와 인터넷', 'Tech and internet', '폰', """
  휴대폰 = mobile phone | 컴퓨터 = computer | 스마트폰 = smartphone | 노트북 = laptop
  인터넷 = internet | 홈페이지 = homepage; website | 이메일 = email | 앱 = app | 화면 = screen
  검색 = search | 배터리 = battery | 저장 = saving; storage | 삭제 = deletion | 답장 = reply
  연결 = connection | 충전 = charging; top-up | 와이파이 = wi-fi | 설정 = settings
  가입 = signing up; joining | 로그인 = login | 비밀번호 = password | 동영상 = video
  파일 = file | 이모티콘 = emoticon; sticker | 공유 = sharing | 댓글 = comment
  문자 = text message; letters | 다운로드 = download"""),
 ('Fun', 'dating', '연애와 우정', 'Dating and friendship', '정', """
  사랑 = love | 연애 = dating; romance | 우정 = friendship | 친구 = friend | 남자 친구 = boyfriend
  여자 친구 = girlfriend | 애인 = lover; sweetheart | 커플 = couple | 데이트 = date
  소개팅 = blind date | 고백 = confession (of love) | 사귀다 = to date; go out with
  헤어지다 = to part; to break up | 반하다 = to fall for | 첫사랑 = first love | 짝사랑 = one-sided love
  결혼 = marriage | 청혼 = marriage proposal | 이별 = parting; farewell | 질투 = jealousy
  싸우다 = to fight; to argue | 화해 = making up | 친하다 = close (friends) | 단짝 = best friend
  설레다 = to flutter (with excitement) | 기념일 = anniversary | 인연 = fate; connection | 오해 = misunderstanding"""),
]

# ───────────────────────────── checker and builder ─────────────────────────────
HANGUL = re.compile(r'^[가-힣]+( [가-힣]+)*$')   # a word: Hangul blocks, single spaces where the dictionary has them
BLOCK = re.compile(r'^[가-힣]$')
squash = lambda s: s.replace(' ', '')
key_words = lambda s: set(re.findall(r'[a-z]+', s.lower())) - SMALL_WORDS


def rows(name):
    for line in (ROOT / 'dict' / name).read_text(encoding='utf-8').splitlines():
        if line and line[0] != '#':
            yield line.split('\t')


def load():
    dic = {}      # spelling -> [(pronunciation, the words in its meanings)], in file order: homonyms share a spelling
    for r in rows('ko-en.tsv'):
        if len(r) >= 3:
            dic.setdefault(r[0], []).append((r[1], key_words(r[2])))
    levels = {}   # TOPIK: spelling -> level 1..6
    for r in rows('topik.tsv'):
        if len(r) >= 2 and r[0].isdigit():
            levels[r[1]] = min(int(r[0]), levels.get(r[1], 9))
    spaced = {}   # spelling without spaces -> the dictionary's spellings, to point at 휴대 전화 when 휴대전화 fails
    for w in dic:
        spaced.setdefault(squash(w), []).append(w)
    return dic, levels, spaced


def pronunciation(entries, meaning):
    """The dictionary's pronunciation for a word ('' when it is said as spelled). Homonyms can be said differently
    (잠자리 dragonfly, 잠자리 [잠짜리] bed): then the line whose meanings share most words with ours.
    Returns (pronunciation, sure)."""
    prons = []
    for p, _ in entries:
        if p not in prons:
            prons.append(p)
    if len(prons) == 1:
        return prons[0], True
    mine = key_words(meaning)
    best = max(entries, key=lambda e: len(e[1] & mine))   # max keeps the first of equals: the commonest line
    return best[0], bool(best[1] & mine)


def meaning_words(e):
    """words in a meaning, not counting the "to" that starts a verb"""
    return sum(len([x for i, x in enumerate(part.split()) if not (i == 0 and x == 'to')]) for part in e.split(';'))


def band(levels):
    """The topic's band from the middle level of its TOPIK words: 1 = TOPIK 1-2, 3 = TOPIK 3-4, 4 = TOPIK 5-6."""
    lv = sorted(l for l in levels if l < 9)
    m = lv[(len(lv) - 1) // 2] if lv else 4
    return 1 if m <= 2 else 3 if m <= 4 else 4


def parse(raw):
    for item in (x.strip() for x in raw.replace('\n', '|').split('|')):
        if item:
            m = re.match(r'^(.+?)\s+=\s+(.+)$', item)
            yield (m.group(1).strip(), m.group(2).strip()) if m else (None, item)


def build():
    dic, levels, spaced = load()
    out, fails, warns, used, said, total = [], [], [], {}, {}, 0
    keys = [t[1] for t in TOPICS]
    for k, n in Counter(keys).items():
        if n > 1 or not re.match(r'^[a-z0-9]+$', k):
            fails.append(f'topic key "{k}" is used {n} times or is not short ascii')
    for i, (g, key, ko, en, hz, raw) in enumerate(TOPICS):
        if not BLOCK.match(hz):
            fails.append(f'{key}: emblem "{hz}" is not a single Hangul block')
        words, seen = [], set()
        for n, (w, e) in enumerate(parse(raw)):
            if w is None:
                fails.append(f'{key}: cannot read "{e}"'); continue
            if w in seen:
                warns.append(f'{key}: {w} is in the topic twice'); continue
            seen.add(w)
            r = ''
            if not HANGUL.match(w):
                fails.append(f'{key}: "{w}" is not written in Hangul')
            elif w not in dic:
                other = [x for x in spaced.get(squash(w), []) if x != w]
                fails.append(f'{key}: {w} is not in the dictionary'
                             + (f'; the dictionary writes it {", ".join(other)}' if other else ''))
            else:
                r, sure = pronunciation(dic[w], e)
                if not sure:
                    warns.append(f'{key}: {w} is said in more than one way and "{e}" does not tell which; '
                                 f'took {r or "the spelling"}')
            if len(e) > MAX_MEANING:
                warns.append(f'{key}: {w} meaning is {len(e)} characters long: "{e}"')
            if meaning_words(e) > MAX_MEANING_WORDS:
                warns.append(f'{key}: {w} meaning has more than {MAX_MEANING_WORDS} words: "{e}"')
            if w in said and said[w][1] != e:
                warns.append(f'{key}: {w} means "{e}" here but "{said[w][1]}" in {said[w][0]}')
            said.setdefault(w, (key, e))
            used.setdefault(w, []).append(key)
            words.append((levels.get(w, 9), n, w, r, e))
        words.sort()
        if len(words) < MIN_WORDS:
            warns.append(f'{key}: only {len(words)} words (fewer than {MIN_WORDS})')
        if len(words) > MAX_WORDS:
            warns.append(f'{key}: {len(words)} words (more than {MAX_WORDS})')
        total += len(words)
        out.append({'g': g, 'k': key, 'zh': ko, 'en': en, 'hz': hz, 'c': COLOURS[i % len(COLOURS)],
                    'b': band([x[0] for x in words]), 'w': [[w, r, e, lv] for lv, _, w, r, e in words]})
    for w, ks in used.items():
        if len(ks) > MAX_TOPICS_PER_WORD:
            warns.append(f'{w} is used in {len(ks)} topics: {", ".join(ks)}')
    return out, fails, warns, total


def main():
    if '--find' in sys.argv:
        want = {squash(x) for x in sys.argv[sys.argv.index('--find') + 1:]}   # 휴대전화 also finds 휴대 전화
        for name in ('ko-en.tsv', 'topik.tsv'):
            col = 0 if name == 'ko-en.tsv' else 1
            for r in rows(name):
                if len(r) > col and squash(r[col]) in want:
                    print(name, ' | '.join(r)[:110])
        return
    out, fails, warns, total = build()
    names = {1: 'TOPIK 1-2', 3: 'TOPIK 3-4', 4: 'TOPIK 5-6'}
    group = None
    for t in out:
        if t['g'] != group:
            group = t['g']; print(f'\n{group}')
        lv = Counter(w[3] for w in t['w'])
        print(f"  {t['k']:<11}{t['hz']} {names[t['b']]:<10}{len(t['w']):>3} words  {t['zh']} / {t['en']}"
              + (f"   [{' '.join(f'{k}:{v}' for k, v in sorted(lv.items()))}]" if '--levels' in sys.argv else ''))
        if '--levels' in sys.argv:
            print('      ' + ' '.join(f'{w[0]}{w[3]}' for w in t['w']))
    print()
    for f in fails: print('FAIL', f)
    for w in warns: print('WARN', w)
    print(f'{len(out)} topics in {len({t["g"] for t in out})} groups, {total} words '
          f'({len({w[0] for t in out for w in t["w"]})} different); bands: '
          + ', '.join(f'{names[b]} {n}' for b, n in sorted(Counter(t['b'] for t in out).items()))
          + f'; {len(fails)} failures, {len(warns)} warnings')
    if fails:
        sys.exit('not written: fix the failures first')
    OUT.write_text('[\n' + ',\n'.join(json.dumps(t, ensure_ascii=False, separators=(',', ':')) for t in out) + '\n]\n',
                   encoding='utf-8', newline='\n')
    print(f'wrote {OUT.relative_to(ROOT).as_posix()}')


if __name__ == '__main__':
    main()
