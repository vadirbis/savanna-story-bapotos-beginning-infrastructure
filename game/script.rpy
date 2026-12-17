# Вы можете расположить сценарий своей игры в этом файле.

# Определение персонажей игры.
define p = Character('Speaker', color="#EFEBEA")
define b = Character('Reference', color="#EFEBEA")
define k1 = Character( " Brown Hyena 1", color="#808080")
define f1 = Character( " Brown Hyena 2", color="#808080")
define f2 = Character( " Brown Hyena 3", color="#808080")
define k2 = Character( " Brown Hyena 3", color="#808080")
define k5 = Character( "Brown Hyena 1", color="#808080")
define f5 = Character( " Brown Hyena 2", color="#808080")
define s4 = Character( "Mother" , color= "#ffa500")
define P = Character( "Bapoto",  color="#ffff00")
define D = Character( "African buffalo",  color="#ffff00")







# Музыка

define audio.musicnormal2 = "music/trevoga.mp3"
define audio.musicnormal3 = "music/funeral_theme.mp3"
define audio.musicnormal4 = "music/noch.mp3"
define audio.musicnormal5 = "music/angel.mp3"
define audio.musicspok = "music/spok.mp3"



image menu_slideshow:
    "gui/sav1.jpg" with dissolve
    pause 2.5
    "gui/sav2.jpg" with dissolve
    pause 2.5
    "gui/sav3.jpg" with dissolve
    pause 2.5
    "gui/sav4.jpg" with dissolve
    pause 2.5
    repeat


# Вместо использования оператора image можете просто
# складывать все ваши файлы изображений в папку images.
# Например, сцену bg room можно вызвать файлом "bg room.png",
# а eileen happy — "eileen happy.webp", и тогда они появятся в игре.
# Описание спрайтов
# Спрайты
image 2 normal = "images/sprite/mother/mother_normal.png"
image f giena = "images/sprite/giena/giena_angry.png"
image k giena = "images/sprite/giena/giena_angry.png"
image y10 giena = "images/sprite/giena/giena_skrimer.png"
image z angry = "images/sprite/buffalo/buffalo.png"










define config.mouse ={}
define config.mouse["default"] = [  ("gui/cursors/cursor.png", 0,0) ]
# Игра начинается здесь:
##
init python:
    g = Gallery ()

    g.locked_button = "images/posters/lock.jpg"





    g.button("ending5")
    g.condition("persistent.ending5")
    g.image("poster5")



    g.button("ending6")
    g.condition("persistent.ending6")
    g.image("poster6")




    g.button("ending7")
    g.condition("persistent.ending7")
    g.image("poster7")



    g.button("ending8")
    g.condition("persistent.ending8")
    g.image("poster8")

label splashscreen:

scene si with dissolve
pause 3
scene black with dissolve

pause 1


scene black with dissolve
pause 1

# НАЗВАНИЕ ПРОЕКТА

show text "{size=58}{b}{color=#E5C15B}Savanna Story{/color}{/b}{/size}{p}{size=40}{b}{color=#F5EAD0}Bapoto's Beginning{/color}{/b}{/size}" with dissolve
pause 3

# ПРЕДСТАВЛЕНИЕ ПРОЕКТА

show text "{size=38}{b}{color=#E5C15B}ПРАКТИЧЕСКИЙ DEVOPS-ПРОЕКТ{/color}{/b}{/size}{p}{size=32}{b}{color=#F5EAD0}Infrastructure & DevOps Engineering{/color}{/b}{/size}{p}{p}{size=30}{color=#F5EAD0}Коммерческая игровая разработка{/color}{p}{p}{size=34}{b}{color=#E5C15B}Бесплатный промо-приквел{/color}{/b}{p}{size=26}{color=#F5EAD0}к завершённой коммерческой игре{/color}{/size}{/size}" with dissolve
pause 6

# О ПРОЕКТЕ

show text "{size=44}{b}{color=#E5C15B}О ПРОЕКТЕ{/color}{/b}{/size}{p}{p}{size=30}{color=#F5EAD0}{b}{color=#E5C15B}Savanna Story: Bapoto's Beginning{/color}{/b} — бесплатный авторский промо-приквел, созданный в рамках практического DevOps-проекта для продвижения моей завершённой коммерческой игры {b}{color=#E5C15B}Savanna Story: Diamond Edition{/color}{/b}.{p}{p}Проект объединяет DevOps-инженерию, администрирование Linux, развёртывание серверной инфраструктуры, автоматизацию, мониторинг, игровую разработку и продвижение собственного коммерческого продукта.{/color}{/size}" with dissolve
pause 9

# АВТОР И РАЗРАБОТЧИК

show text "{size=44}{b}{color=#E5C15B}АВТОР И РАЗРАБОТЧИК{/color}{/b}{/size}{p}{p}{size=32}{color=#F5EAD0}{b}{color=#E5C15B}Ирбис (Irbis){/color}{/b} — мой авторский псевдоним. Я являюсь автором и разработчиком {b}Savanna Story: Diamond Edition{/b} и её бесплатного промо-приквела {b}Bapoto's Beginning{/b}.{p}{p}Я также самостоятельно разработал DevOps-инфраструктуру игрового проекта: серверную архитектуру, автоматизацию развёртывания, мониторинг и техническое сопровождение.{p}{p}Оба игровых проекта являются частью моей авторской вселенной {b}{color=#E5C15B}Savanna Story{/color}{/b}.{/color}{/size}" with dissolve
pause 9

# АРХИТЕКТУРА ПРОЕКТА

show text "{size=44}{b}{color=#E5C15B}АРХИТЕКТУРА DEVOPS-ПРОЕКТА{/color}{/b}{/size}{p}{p}{size=31}{color=#F5EAD0}Для ознакомления с технической архитектурой Savanna Story: Bapoto's Beginning предусмотрен отдельный раздел {b}{color=#E5C15B}Architecture{/color}{/b} в главном меню.{p}{p}В нём представлена схема серверной инфраструктуры, основные компоненты, используемые технологии и направления развития проекта.{p}{p}Дополнительная техническая документация и конфигурационные файлы доступны в репозитории проекта на GitHub.{/color}{/size}" with dissolve
pause 10

# КОММЕРЧЕСКИЙ ПРОЕКТ

show text "{size=42}{b}{color=#E5C15B}ЗАВЕРШЁННЫЙ КОММЕРЧЕСКИЙ ПРОЕКТ{/color}{/b}{/size}{p}{p}{size=38}{b}{color=#E5C15B}Savanna Story: Diamond Edition{/color}{/b}{/size}{p}{p}{size=30}{color=#F5EAD0}Полноценный завершённый коммерческий игровой продукт, разработанный мной и выпущенный в Steam.{p}{p}Жанр: нелинейная визуальная новелла с элементами драмы.{p}{p}Действие основной истории происходит в 2012 году.{/color}{/size}" with dissolve
pause 9

# ИНТЕРЕС АУДИТОРИИ

show text "{size=42}{b}{color=#E5C15B}ПОДТВЕРЖДЕНИЕ ИНТЕРЕСА АУДИТОРИИ{/color}{/b}{/size}{p}{p}{size=32}{b}{color=#E5C15B}Страница игры в Steam:{/color}{/b}{p}{a=https://store.steampowered.com/app/2666490/Savanna_Story_Diamond_Edition/?l=english}{color=#F5D98A}Savanna Story: Diamond Edition — Steam{/color}{/a}{p}{p}{b}{color=#E5C15B}Видео прохождения игры:{/color}{/b}{p}{a=https://www.youtube.com/watch?v=ijdIl6BswiQ}{color=#F5D98A}Смотреть прохождение на YouTube{/color}{/a}{p}{p}Видео прохождения набрало около {size=38}{b}{color=#FFD700}344 000 просмотров{/color}{/b}{/size}, демонстрируя интерес аудитории к игровому проекту.{/size}" with dissolve
pause 11

# ПРОМО-ПРИКВЕЛ

show text "{size=44}{b}{color=#E5C15B}БЕСПЛАТНЫЙ ПРОМО-ПРОЕКТ{/color}{/b}{/size}{p}{p}{size=31}{color=#F5EAD0}{b}{color=#E5C15B}Savanna Story: Bapoto's Beginning{/color}{/b} — самостоятельная бесплатная история о львёнке Бапото и событиях, предшествующих основной игре.{p}{p}Приквел знакомит новую аудиторию с персонажами, атмосферой и вселенной {b}Savanna Story{/b}, привлекая внимание к коммерческой игре {b}{color=#E5C15B}Diamond Edition{/color}{/b}.{p}{p}Одновременно проект служит практической площадкой для разработки, развёртывания и демонстрации DevOps-инфраструктуры собственного игрового продукта.{/color}{/size}" with dissolve
pause 11

# ТЕХНИЧЕСКАЯ ЦЕЛЬ

show text "{size=44}{b}{color=#E5C15B}ЧТО РЕАЛИЗОВАНО В ПРОЕКТЕ{/color}{/b}{/size}{p}{p}{size=32}{color=#F5EAD0}В проекте на практике применена {b}{color=#E5C15B}DevOps-инженерия{/color}{/b} на примере собственного игрового продукта: спроектирована серверная инфраструктура, настроены сетевые службы и безопасность, развёрнуты веб-сервер и база данных, автоматизированы процессы, налажены мониторинг и анализ журналов.{p}{p}Главный результат — инфраструктура, которую можно развернуть, проверить, контролировать и поддерживать на протяжении жизненного цикла проекта.{/color}{/size}" with dissolve
pause 9

# ТЕХНОЛОГИЧЕСКИЙ СТЕК

show text "{size=44}{b}{color=#E5C15B}ТЕХНОЛОГИЧЕСКИЙ СТЕК{/color}{/b}{/size}{p}{p}{size=27}{color=#F5EAD0}{b}{color=#E5C15B}ЭТАП 1 — БАЗОВАЯ ИНФРАСТРУКТУРА{/color}{/b}{p}{p}Ubuntu Server 24.04 LTS · VirtualBox · Ren'Py 8.5.3{p}{p}Linux CLI · TCP/IP · IPv4 · DHCP · DNS · ICMP · Netplan{p}{p}OpenSSH · SSH-ключи · scp · ufw · iptables · nftables{p}{p}Nginx · Apache · HTTP · PostgreSQL · SQL{p}{p}Bash · Python · cron · systemd · Git{p}{p}Node Exporter · Prometheus · Grafana{p}{p}journalctl · dmesg · GoAccess · grep · awk · sed{p}{p}{b}{color=#E5C15B}ЭТАП 2 — КОНТЕЙНЕРИЗАЦИЯ И АВТОМАТИЗАЦИЯ{/color}{/b}{p}{p}Docker · Docker Compose · GitHub Actions{/color}{/size}" with dissolve
pause 13



# ТРИ НАПРАВЛЕНИЯ

show text "{size=44}{b}{color=#E5C15B}ТРИ НАПРАВЛЕНИЯ ОДНОГО ПРОЕКТА{/color}{/b}{/size}{p}{p}{size=30}{color=#F5EAD0}{b}{color=#E5C15B}DevOps Engineering{/color}{/b} — проектирование, развёртывание, автоматизация, мониторинг и сопровождение игровой инфраструктуры.{p}{p}{b}{color=#E5C15B}Game Development{/color}{/b} — авторская разработка завершённого коммерческого игрового продукта и промо-приквела.{p}{p}{b}{color=#E5C15B}Promotion{/color}{/b} — создание бесплатного приквела и продвижение основной игры для привлечения аудитории.{/color}{/size}" with dissolve
pause 10

# КОНТАКТЫ

show text "{size=44}{b}{color=#E5C15B}КОНТАКТЫ{/color}{/b}{/size}{p}{p}{size=32}{color=#F5EAD0}Связь с автором и разработчиком:{/color}{p}{p}{a=https://t.me/vadirbis}{color=#F5D98A}Telegram: @vadirbis{/color}{/a}{p}{p}{a=https://www.instagram.com/vadim_bure_musin?jplx=MWh1bjhzNnB1c3hjNQ==}{color=#F5D98A}Instagram: @vadim_bure_musin{/color}{/a}{/size}" with dissolve
pause 8


# ФИНАЛ

show text "{size=54}{b}{color=#E5C15B}Savanna Story{/color}{/b}{/size}{p}{size=39}{b}{color=#F5EAD0}Bapoto's Beginning{/color}{/b}{/size}{p}{p}{size=29}{color=#F5EAD0}Бесплатный промо-проект к завершённой коммерческой игре{/color}{p}{p}{size=34}{b}{color=#E5C15B}Savanna Story: Diamond Edition{/color}{/b}{/size}{p}{p}{size=30}Автор и разработчик — {b}{color=#E5C15B}Ирбис (Irbis){/color}{/b}.{p}{p}{size=38}{b}{color=#FFD700}Добро пожаловать во вселенную Savanna Story!{/color}{/b}{/size}{/size}" with dissolve
pause 8

scene black with dissolve
pause 1
return






init -1:
    $ on_off =False



label start:
    scene black with dissolve



    pause 1


    show text "{b}{color=#ffff00}Добро пожаловать в приключния и мир Savanna Story!{/b}{/}" with dissolve
    pause 5

    scene pwts05 with fade

    play music musicspok


    p "Львёнок Бапота из любопытства решил уйти из прайда и исследовать окружающий мир."

    p "Но он ещё не знает, какие испытания его ждут и насколько важно быть готовым к неожиданностям."

    p "На его пути три испытания. Каждое проверит его внимательность, осторожность и умение правильно распоряжаться своими силами."

    p "Если Бапота допустит ошибку, его ждёт одна из трёх плохих концовок. Если он справится со всеми испытаниями, то сможет вернуться домой и открыть хорошую концовку."

    p "Помоги Бапоте принимать правильные решения. Ведь даже в саванне успех зависит от подготовки, безопасности и ответственности!"

    p "Всё в твоих руках!"


    scene black with dissolve
    pause 1


show text"{b}{color=#ffff00} Испытание 1 {p}{/b}{/}" with dissolve

pause 5
play music musicnormal5
scene pwts11 with fade


show 2 normal

s4 "Доброе утро Бапота, я пошла на охоту никуда не уходи сынок."
P  "Хорошо мама."

hide 2 normal

P "Как скучно тут в прайде все мне запрещают я не хочу соблюдать ни каких правил пойду на юг от своего прайда хочу приключении без оглядки!"

scene black with dissolve
pause 1

scene pwts15  with fade

P " Ура я самостоятелный "
P " Как же круто деалть все самому! "
play music musicnormal2
show z angry
P "Тут рядом стадо буйволов! Что мне делать?!"

p "Бапота оказался в опасной ситуации. Как поступить? Важно не поддаваться панике, оценить обстановку и выбрать безопасный путь!"

menu:

    #Концовка1 Львенок ранился от Буйволов

    "Поддаться панике и действовать без оценки ситуации!":

        scene pwts17
        play music musicnormal3
        hide z angry
        p "Плохой выбор! Бапота из-за паники чуть не столкнулся с буйволом! Мама успела его спасти, но ему запретили гулять. Бапота понял, что самостоятельность требует внимательности и ответственности. В DevOps тоже нельзя устранять проблемы наугад: сначала нужно изучить ситуацию, проверить журналы и найти причину сбоя!"

        scene black with dissolve
        pause 1
        show text "{size=40}{b}{color=#ff0000}Концовка 1: Инцидент без диагностики{/color}{/b}{/size}" with dissolve
        pause 5

        $ persistent.ending5 = True

        jump Trevor4




        return





    "Оценить обстановку и найти безопасный путь!":

        hide z angry
        P "Так нужно осмотреться! "
        scene pwts24 with fade
        P "Отлично буйволы не бегут прямо на меня зря я паниковал пойду обойду их тут красивый пейзаж!"

scene black with dissolve
pause 1
show text"{b}{color=#ffff00} Испытание 2  {p}{/b}{/}" with dissolve

pause 5

scene pwts24 with fade

play music musicnormal5

P "Уфф добежал! "
P "Не знал что когда ты самостоятельный все решение на мне, это не так круто! "
P  "Моя мама там вообще паникует наверное какой я дурак! Я уже потерялся!"
P  "Я далеко убежал!"
P  "Мне страшно!"
P  "Так без паники нужно успокоиться!"

show k giena at left
show f giena at right
play music musicnormal2

k5 "Привет, львёнок! Рядом много еды, пойдём со мной! И я знаю, где твоя мама!"

P "Так хочется кушать! Но я совсем не знаю эту гиену. Она кажется дружелюбной, но можно ли ей доверять?"

p "Бапота столкнулся с незнакомцем, который обещает помощь и безопасность. Но стоит ли доверять непроверенному источнику?"
menu:

    # Концовка 2 Львенка чуть не скушали

    "Довериться непроверенному источнику!":

        scene pwts24 with fade
        show k giena at left
        show f giena at right
        play music musicnormal3

        k5 "  Львенок очень плохо видимо тебя воспитывали чужим доверять нельзя!"


        hide k giena at left
        hide f giena at right

        show y10 giena

        b "Укус лапы."

        P "Больно!!!"
        hide  y10 giena

        scene pwts25

        p "Бапоте повезло: мама нашла его, и гиены не успели его съесть! Но теперь он понял, насколько опасно доверять незнакомцам. В DevOps безопасность начинается с проверки источников, ограничения доступа и принципа минимальных привилегий. Одна ошибка может поставить под угрозу всю систему!"

        scene black with dissolve
        pause 1
        show text "{size=40}{b}{color=#ff0000}Концовка 2: Нарушение безопасности{/color}{/b}{/size}" with dissolve
        pause 5

        $ persistent.ending6 = True

        jump Trevor3

        return





    "Отказаться и не доверять незнакомцу!":
        scene pwts24 with fade
        show k giena at left
        show f giena at right

        P " Я сам найду маму и еду тоже! "



        k5 "Самостоятельный какой ну поглядите!"

        k5 "А мы тебя все равно скушаем беги!"
        P "АААААААА!!!!! Надо бежать!!!"

scene black with dissolve
pause 1
show text"{b}{color=#ffff00} Испытание 3 Финальное! {p}{/b}{/}" with dissolve
pause 5
hide k giena at left
hide f giena at right

play music musicnormal4
scene pwts20
P "Уфф, убежал! Это какой-то ужас!"

P "Мне повезло, что гиена была медленной. Я успел убежать!"

P "И что мне делать дальше? Нужно подумать, хватит ли у меня сил продолжать путь!"

scene pwts39

P "Вижу знакомую речку. Могу пополнить свои силы, попив воды, прежде чем отправиться дальше!"

scene pwts20

P "Или сразу пойти искать маму? Но хватит ли мне энергии на весь путь? Нельзя забывать о своих ресурсах!"

menu:

    # Концовка 3 Львенок вернулся к маме истощенным

    "Продолжить путь, не пополнив ресурсы!":

        scene pwts18 with dissolve

        play music musicnormal3


        P " Так я почти добрался мне плохо!!"
        show 2 normal

        s4 "Сынок!!!! Я нашла тебя!"
        s4 "Я же тебе говорила никуда не уходить!"
        P  "Мама я теряю созание!"
        s4 "Сынок!!!!!!"
        scene pwts21
        p "Мама спасла сына, но из-за истощения иммунитет Бапото ослаб, и ему потребовалось время на восстановление. Он понял, что нельзя расходовать все силы без расчёта. В DevOps похожая ситуация возникает, когда система использует ресурсы без запаса: нехватка памяти, процессорного времени или дискового пространства может привести к сбоям. Поэтому ресурсы нужно контролировать и планировать заранее!"







        scene black with dissolve
        pause 1
        show text "{size=40}{b}{color=#ff0000}Концовка 3: Исчерпание ресурсов{/color}{/b}{/size}" with dissolve
        pause 5
        $ persistent.ending7 = True

        jump Trevor2

        return








# Концовка 4 Львенок вернулся к маме сильным

    "Восстановить силы и подготовиться к дальнейшему пути!":

        scene  pwts39

        P "Попил воды! Теперь всё отлично!"
        P "Силы восстановлены! Теперь я готов продолжать путь!"
        P "Я понял: нельзя расходовать все свои ресурсы без плана. Нужно следить за своими силами и вовремя восстанавливаться!"

        show 2 normal

        play music musicspok

        s4 "Сынок!!!! Я нашла тебя!"
        s4 "Я же тебе говорила никуда не уходить!"
        P "Мама, прости меня! Я понял, что значит быть ответственным. Самостоятельность — это не просто делать всё самому, а думать о последствиях своих решений!"

        s4 "Я рада, что ты усвоил этот урок, сынок! Важно быть внимательным, осторожным и заботиться о себе. И помни: семья — это главное! Никогда не скрывай ничего от близких. Я тебя люблю, сынок!"

        P "Я тебя тоже, мама! Теперь я знаю: чтобы справляться с трудностями, нужно готовиться, проверять свои решения и беречь свои силы!"
        scene pwts05

        p "Мама спасла сына! Благодаря этому приключению Бапота понял, что такое ответственность, подготовка и умение принимать правильные решения! В мире DevOps эти принципы помогают создавать надёжные системы и предотвращать ошибки. Спасибо за внимание! Полная версия игры Savanna Story: Diamond Edition доступна в Steam!"






        scene black with dissolve
        pause 1
        show text "{size=40}{b}{color=#E5C15B}Концовка 4: Стабильность и ответственность{/color}{/b}{/size}" with dissolve
        pause 5

        $ persistent.ending8 = True

label Trevor:
    scene black with dissolve
    pause 1
    show text "{b}{color=#ffff00}Спасибо всем вам за внимание!{/color}{/b}"
    pause 35
    jump creditz

init:
    transform txt_up:
        yalign 1.5
        linear 15.0 yalign -1.5

label Trevor2:
    scene black with dissolve
    pause 1
    show text "{b}{color=#ffff00}Спасибо всем вам за внимание!{/color}{/b}"
    pause 35
    jump creditz

init:
    transform txt_up:
        yalign 1.5
        linear 15.0 yalign -1.5

label Trevor3:
    scene black with dissolve
    pause 1
    show text "{b}{color=#ffff00}Спасибо всем вам за внимание!{/color}{/b}"
    pause 35
    jump creditz

init:
    transform txt_up:
        yalign 1.5
        linear 15.0 yalign -1.5

label Trevor4:
    scene black with dissolve
    pause 1
    show text "{b}{color=#ffff00}Спасибо всем вам за внимание!{/color}{/b}"
    pause 35
    jump creditz

init:
    transform txt_up:
        yalign 1.5
        linear 15.0 yalign -1.5




label creditz:
    scene black with dissolve
    pause 1
    show text "{p}Автор Ирбис{p}Движок - Ren'Py{p}Музыка:{p}Hunter-Meditation Relaxation Club{p}Final Boss - Valentin Ducloux{p}Thrilling Intense Action Final - Bobby Cole{p}Tribe - Neil Cross{p}Rupture - Remy{p}Funeral Grief - Faithful Fathers{p}Blood Line - Constantine{p}Angel Of Healing - Stephen Rhodes{p}Need To Feel Loved - Adam K & Soha{p}Tears Of Love{p}Следы - Рома Левобережный{p}Jump of the Night (Remix) - Mr.bandana100{p}" at txt_up
    pause 15


init python:

    def reset_game_progress():

        # Удаление всех игровых сохранений.
        for slot in renpy.list_slots():
            renpy.unlink_save(slot)

        # Сброс постоянных данных и прогресса.
        persistent._clear(progress=True)
        renpy.save_persistent()

        # Перезапуск игры.
        renpy.full_restart()