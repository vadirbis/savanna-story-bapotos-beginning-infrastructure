## This file contains options that can be changed to customize your game.
##
## Lines beginning with two '#' marks are comments, and you shouldn't uncomment
## them. Lines beginning with a single '#' mark are commented-out code, and you
## may want to uncomment them when appropriate.


## Basics ######################################################################

## A human-readable name of the game. This is used to set the default window
## title, and shows up in the interface and error reports.
##
## The _() surrounding the string marks it as eligible for translation.

define config.name = _("Savanna Story: Bapoto's Beginning")
define config.language = "russian"


## Determines if the title given above is shown on the main menu screen. Set
## this to False to hide the title.

define gui.show_name = False


## The version of the game.

define config.version = "Final-Version"


## Text that is placed on the game's about screen. Place the text between the
## triple-quotes, and leave a blank line between paragraphs.


define gui.about = _p("""

{b}Savanna Story: Bapoto's Beginning{/b}{p}

{b}Практический DevOps-проект · Коммерческая игровая разработка · Бесплатный промо-приквел{/b}{p}

{b}О проекте{/b}{p}

{b}Savanna Story: Bapoto's Beginning{/b} — завершённый практический проект, в котором реализованы DevOps-инструменты на примере собственного коммерческого игрового продукта.{p}

Проект объединяет три направления:{p}

1. {b}DevOps{/b} — проектирование, развёртывание, автоматизация, мониторинг и обслуживание инфраструктуры вокруг собственного игрового продукта.{p}
2. {b}Коммерческая игровая разработка{/b} — использование уже выпущенной коммерческой игры Savanna Story: Diamond Edition в качестве основы реального авторского проекта.{p}
3. {b}Промо-разработка{/b} — создание бесплатного самостоятельного приквела, предназначенного для продвижения основной игры и знакомства аудитории с её вселенной.{p}

Автор и разработчик обоих игровых проектов — {b}Ирбис (Irbis){/b}. Ирбис — мой авторский псевдоним.{p}

Основная игра {b}Savanna Story: Diamond Edition{/b} — завершённый коммерческий продукт, выпущенный в Steam. Промо-приквел посвящён львёнку Бапото и событиям, предшествующим основной истории.{p}

{b}Основная техническая цель{/b}{p}

Показано практическое применение DevOps-инструментов в рамках единого проекта: от виртуальных машин, сетей и веб-сервера до контейнеров и CI/CD.{p}

{b}Архитектура проекта — Architecture{/b}{p}

В главном меню игры доступен отдельный раздел {b}Architecture{/b}, посвящённый технической архитектуре проекта Savanna Story: Bapoto's Beginning.{p}

В нём представлена наглядная схема инфраструктуры, основные серверные компоненты, используемые технологии, мониторинг, автоматизация и план развития проекта по двум этапам.{p}

Раздел позволяет ознакомиться с общей структурой DevOps-инфраструктуры, а подробная техническая документация, конфигурационные файлы и материалы реализации размещены в репозитории проекта на GitHub.{p}

{b}Основной коммерческий проект{/b}{p}

{b}Savanna Story: Diamond Edition{/b}{p}

— Автор и разработчик: Ирбис (Irbis).{p}
— Статус: завершённый коммерческий продукт.{p}
— Платформа распространения: Steam.{p}
— Жанр: нелинейная визуальная новелла с элементами драмы.{p}
— Движок: Ren'Py.{p}

{b}Музыка:{p}
Hunter-Meditation Relaxation Club{p}
Final Boss-Valentin Ducloux{p}
Thrilling Intense Action Final- Bobby Cole{p}
Tribe-Neil Cross{p}
Rupture- Remy{p}
Funeral Grief- Faithful Fathers{p}
Blood Line - Constantine{p}
Angel Of Healing- Stephen Rhodes{p}
Need To Feel Loved- Adam K & Soha{p}
Tears Of Love{p}
Следы-Рома Левобережный{p}
Jump of the Night(Remix)-Mr.bandana100{p}
Собака Баскервилей-Шерлок Холмс{p}
Rise Of The Machines Cyber Fury-AUDIO SPARX{p}
Sentimento-Giancarlo Silva{p}
The Warsaw Solution{p}

{b}Страница игры в Steam:{/b}{p}

{a=https://store.steampowered.com/app/2666490/Savanna_Story_Diamond_Edition/?l=english}Savanna Story: Diamond Edition — Steam{/a}{p}

{b}Видео прохождения игры:{/b}{p}

{a=https://www.youtube.com/watch?v=ijdIl6BswiQ}Смотреть прохождение игры на YouTube{/a}{p}

Видео прохождения набрало около {b}344 000 просмотров{/b}, демонстрируя интерес аудитории к игровому проекту.{p}

{b}Назначение промо-приквела{/b}{p}

Бесплатный приквел {b}Savanna Story: Bapoto's Beginning{/b} создан, чтобы познакомить новую аудиторию с Бапото, атмосферой и вселенной Savanna Story, привлечь внимание к полной коммерческой версии и расширить существующий игровой проект.{p}

При этом приквел представляет собой самостоятельную историю и не раскрывает ключевые сюжетные события оригинальной игры.{p}

{b}DevOps — реализация технологического стека{/b}{p}

В рамках проекта создана и задокументирована локальная инфраструктура на базе Ubuntu Server 24.04 LTS. Технологии разделены на два этапа реализации.{p}

{b}Этап 1 — базовая инфраструктура:{/b}{p}

— {b}Platform:{/b} Ubuntu Server 24.04 LTS, VirtualBox.{p}
— {b}Game Engine:{/b} Ren'Py 8.5.3 SDK.{p}
— {b}Linux Administration:{/b} файловая иерархия, права доступа (chmod, chown, SUID/SGID/Sticky), ACL, пользователи и группы, sudo/visudo, процессы и сигналы, диски и память.{p}
— {b}Networking:{/b} TCP/IP, IPv4, подсети, DHCP, DNS, ICMP, Netplan, режимы сети VirtualBox.{p}
— {b}Security:{/b} OpenSSH, SSH-ключи ed25519, scp, SSH-туннели, ufw, iptables, nftables.{p}
— {b}Web Server:{/b} Nginx, виртуальные хосты, Apache (обзорно), HTTP-коды и диагностика 502/503/504.{p}
— {b}Database:{/b} PostgreSQL, SQL, pg_hba.conf, pg_dump, pg_restore.{p}
— {b}Automation:{/b} Bash, Python, cron, systemd.{p}
— {b}Log Analysis:{/b} journalctl, dmesg, grep, awk, sed, GoAccess.{p}
— {b}Monitoring:{/b} Node Exporter, Prometheus, Grafana.{p}
— {b}Version Control:{/b} Git.{p}

{p}

{b}Этап 2 — контейнеризация и автоматизация:{/b}{p}

— {b}Containers:{/b} Docker, Docker Compose.{p}
— {b}CI/CD:{/b} GitHub Actions.{p}

{p}

{b}Контакты автора и разработчика{/b}{p}

{a=https://t.me/vadirbis}Telegram: @vadirbis{/a}{p}
{a=https://www.instagram.com/vadim_bure_musin?jplx=MWh1bjhzNnB1c3hjNQ==}Instagram: @vadim_bure_musin{/a}{p}

{b}Репозиторий проекта:{/b}{p}

savanna-story-bapotos-beginning-infrastructure{p}

Подробная техническая документация, конфигурации, скрипты, схемы сети и разборы инцидентов размещаются в репозитории GitHub.{p}

{b}Итог:{/b} оба этапа завершены, а всё перечисленное реализовано и задокументировано. Спасибо, что заглянули в мою саванну!

""")


## Короткое название игры, используемое для исполняемых файлов и директорий при
## постройке дистрибутивов. Оно должно содержать текст формата ASCII и не должно
## содержать пробелы, двоеточия и точки с запятой.

define build.name = "SavannaStoryBapotoBeginning"


## Sounds and music ############################################################

## These three variables control, among other things, which mixers are shown
## to the player by default. Setting one of these to False will hide the
## appropriate mixer.

define config.has_sound = True
define config.has_music = True
define config.has_voice = True


## To allow the user to play a test sound on the sound or voice channel,
## uncomment a line below and use it to set a sample sound to play.

# define config.sample_sound = "sample-sound.ogg"
# define config.sample_voice = "sample-voice.ogg"


## Uncomment the following line to set an audio file that will be played while
## the player is at the main menu. This file will continue playing into the
## game, until it is stopped or another file is played.

define config.main_menu_music = "main-menu-theme.ogg"

define config.end_splash_transition=Dissolve (1.0)

## Transitions #################################################################
##
## These variables set transitions that are used when certain events occur.
## Each variable should be set to a transition, or None to indicate that no
## transition should be used.

## Entering or exiting the game menu.

define config.enter_transition = dissolve
define config.exit_transition = dissolve


## Between screens of the game menu.

define config.intra_transition = dissolve


## A transition that is used after a game has been loaded.

define config.after_load_transition = None


## Used when entering the main menu after the game has ended.

define config.end_game_transition = None


## A variable to set the transition used when the game starts does not exist.
## Instead, use a with statement after showing the initial scene.


## Window management ###########################################################
##
## This controls when the dialogue window is displayed. If "show", it is always
## displayed. If "hide", it is only displayed when dialogue is present. If
## "auto", the window is hidden before scene statements and shown again once
## dialogue is displayed.
##
## After the game has started, this can be changed with the "window show",
## "window hide", and "window auto" statements.

define config.window = "auto"


## Transitions used to show and hide the dialogue window

define config.window_show_transition = Dissolve(.2)
define config.window_hide_transition = Dissolve(.2)


## Preference defaults #########################################################

## Controls the default text speed. The default, 0, is infinite, while any other
## number is the number of characters per second to type out.

default preferences.text_cps = 0


## The default auto-forward delay. Larger numbers lead to longer waits, with 0
## to 30 being the valid range.

default preferences.afm_time = 15


## Save directory ##############################################################
##
## Controls the platform-specific place Ren'Py will place the save files for
## this game. The save files will be placed in:
##
## Windows: %APPDATA\RenPy\<config.save_directory>
##
## Macintosh: $HOME/Library/RenPy/<config.save_directory>
##
## Linux: $HOME/.renpy/<config.save_directory>
##
## This generally should not be changed, and if it is, should always be a
## literal string, not an expression.

define config.save_directory = "SavannaStoryBapotoBeginningPromo"


## Icon ########################################################################
##
## The icon displayed on the taskbar or dock.

define config.window_icon = "gui/window_icon.png"


## Build configuration #########################################################
##
## This section controls how Ren'Py turns your project into distribution files.

init python:

    ## The following functions take file patterns. File patterns are case-
    ## insensitive, and matched against the path relative to the base directory,
    ## with and without a leading /. If multiple patterns match, the first is
    ## used.
    ##
    ## In a pattern:
    ##
    ## / is the directory separator.
    ##
    ## * matches all characters, except the directory separator.
    ##
    ## ** matches all characters, including the directory separator.
    ##
    ## For example, "*.txt" matches txt files in the base directory, "game/
    ## **.ogg" matches ogg files in the game directory or any of its
    ## subdirectories, and "**.psd" matches psd files anywhere in the project.

    ## Classify files as None to exclude them from the built distributions.

    build.classify('**~', None)
    build.classify('**.bak', None)
    build.classify('**/.**', None)
    build.classify('**/#**', None)
    build.classify('**/thumbs.db', None)

    ## To archive files, classify them as 'archive'.

    # build.classify('game/**.png', 'archive')
    # build.classify('game/**.jpg', 'archive')

    ## Files matching documentation patterns are duplicated in a mac app build,
    ## so they appear in both the app and the zip file.

    build.documentation('*.html')
    build.documentation('*.txt')




## The username and project name associated with an itch.io project, separated
## by a slash.

# define build.itch_project = "renpytom/test-project"
