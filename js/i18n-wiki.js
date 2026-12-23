/**
 * Interface texts of the wiki (index.html), es/en/jp.
 * Imported by the page scripts that need it; importing it registers the texts in js/i18n.js.
 */

import { addStrings } from "./i18n.js";

export const strings = {
    es: {
        skipLink: "Saltar al archivo",
        onlineStatus: "EN LÍNEA",
        pageTitle: "Codex Ignis",
        introCopy: "Archivo de combate de Stellaris para el canal de YouTube <a href=\"https://www.youtube.com/@IgnisStellaris\" target=\"_blank\" rel=\"noopener noreferrer\">@IgnisStellaris</a>. Formando almirantes desde 2200.",
        indexHeading: "ÍNDICE",
        homeEntryTitle: "Inicio",
        searchLabel: "Buscar registros",
        searchPlaceholder: "Buscar…",
        waitingRecords: "Esperando registros del archivo.",
        noRecordsToSearch: "No hay registros disponibles para buscar todavía.",
        noMatches: "No hay coincidencias.",
        matchesFound: (n) => `${n} registro(s) encontrado(s).`,
        imageMissing: (alt) => `Imagen no disponible: ${alt}`,
        noActiveEntriesIndex: "sin entradas activas",
        introPrompt: "<span class=\"prompt\"><span aria-hidden=\"true\">›</span> Terminal de conocimiento / Inicio</span>",
        statusInitialized: "ESTADO / INICIALIZADO",
        statusActive: "REGISTRO / ACTIVO",
        emptyGlyph: "[ 00 ]",
        readyTitle: "El archivo está listo.",
        welcomeHtml: `<br />
            Canal dedicado a subir noticias, gameplay, guías y curiosidades sobre Stellaris en español.<br />
            <br />
            Suelo cubrir los diarios de desarrollo cada semana y hago directos los fines de semana con partidas de un jugador y cooperativas. ¡También cazo logros de vez en cuando!<br />
            <br />
            Hago directos en YouTube <a href="https://www.youtube.com/@IgnisStellaris" target="_blank" rel="noopener noreferrer">@IgnisStellaris</a> y en Twitch <a href="https://www.twitch.tv/ignisost" target="_blank" rel="noopener noreferrer">@IgnisOST</a><br />
            <br />
            📅 Horario de directo (viernes y sábado)<br />
            🇪🇸 España 22:30<br />
            🇦🇷 Argentina 18:30<br />
            🇨🇱 Chile 18:30<br />
            🇨🇴 Colombia 16:30<br />
            🇵🇪 Perú 16:30<br />
            🇲🇽 México 15:30<br />
            <br />
            Únete al canal de Discord de la comunidad <a href="https://discord.com/invite/PE2vGqxZpz" target="_blank" rel="noopener noreferrer">aquí</a>.<br />
            <br />
            <strong><a href="#archivo">Wiki</a></strong>: Guías de Stellaris centradas en el combate: diseños de naves mecánicas, biológicas, de fauna espacial y especiales, y flotas recomendadas para cada etapa de la partida y contra las crisis.<br />
            <br />
            <strong><a href="bingo.html">Bingo</a></strong>: Bingos de orígenes, principios, éticas, autoridades, tecnologías y DLC para marcar lo que ya has jugado o retar a tus amigos. Se descarga como imagen para compartirlo.<br />
            <br />
            <strong><a href="architect.html">Architect</a></strong>: Simulador de planetas. Planifica la economía de un planeta antes de construirlo, con distritos, edificios, trabajos, políticas, edictos y modificadores sacados de los archivos del juego. Calcula producción, mantenimiento, estabilidad y tiempo de construcción, y guarda tus planetas e imperios.<br />
            <br />
            <strong><a href="tech-tree.html">Árbol de tecnologías</a></strong>: Todas las tecnologías del juego por área, campo y nivel, con sus requisitos y todo lo que desbloquean. Busca una tecnología, sigue su cadena de prerrequisitos y compara versiones del juego.<br />
            <br />
            <strong><a href="testellaris.html">Testellaris</a></strong>: Juego de preguntas sobre Stellaris con cinco niveles de dificultad, vidas y comodines. Las preguntas salen de los archivos del juego y de la wiki, y las mejores puntuaciones entran en el salón de la fama.`,
        footerText: "CODEX_IGNIS · volcando base de conocimiento",
        documentDescription: "Archivo de conocimiento personal de Stellaris centrado en combate y estrategia militar.",
        a11yOnlineStatus: "Sistema en línea",
        a11yArchiveExplorer: "Explorador del archivo",
        a11yKnowledgeNav: "Navegación de conocimiento",
        a11yEntryCount: "Número de entradas",
        a11yAdSlot: "Espacio publicitario reservado",
        a11yLegalNav: "Información legal",
        a11yCloseImage: "Cerrar imagen",
        a11yImageViewer: "Visor de imágenes",
        a11yZoomImage: "Ampliar imagen",
        // T2607: words of the game concept icons of the articles (js/wiki-icons.js): tooltip and alt text.
        wikiIconUpkeep: "Mantenimiento",
        wikiIconProduction: "Producción",
        wikiIconEfficiency: "Eficiencia",
        wikiIconUpkeepChange: "Cambio de mantenimiento",
        wikiIconHousing: "Vivienda",
        wikiIconAmenities: "Servicios",
        wikiIconStability: "Estabilidad",
        wikiIconCrime: "Criminalidad",
        wikiIconHappiness: "Felicidad",
        wikiIconPop: "Pops",
        wikiIconPopUpkeep: "Mantenimiento de pops",
        wikiIconJob: "Empleos",
        wikiIconUnemployed: "Desempleados",
        wikiIconBuildTime: "Tiempo de construcción",
        wikiIconBuildSpeed: "Velocidad de construcción",
        wikiIconUpgrade: "Mejora",
        wikiIconDistrict: "Distrito",
        wikiIconZone: "Zona",
        wikiIconBuilding: "Edificio",
        wikiIconTradeValue: "Valor comercial",
        wikiIconEmpireModifier: "Modificador de imperio",
        wikiIconRuler: "Gobernantes",
        wikiIconSpecialist: "Especialistas",
        wikiIconWorker: "Obreros",
        wikiIconComplexDrone: "Drones complejos",
        wikiIconSimpleDrone: "Drones simples",
        wikiIconCivilian: "Civiles",
        wikiIconSlave: "Esclavos",
        wikiIconBioTrophy: "Biotrofeos",
        // T4802: military and diplomacy concepts (official game names).
        wikiIconHull: "Casco",
        wikiIconArmor: "Blindaje",
        wikiIconShield: "Escudos",
        wikiIconEvasion: "Evasión",
        wikiIconSpeed: "Velocidad sublumínica",
        wikiIconCloaking: "Potencia de camuflaje",
        wikiIconEnergyWeapon: "Armas de energía",
        wikiIconKineticWeapon: "Armas cinéticas",
        wikiIconExplosiveWeapon: "Armas explosivas",
        wikiIconStrikeCraft: "Naves de ataque",
        wikiIconPointDefense: "Defensa de precisión",
        wikiIconFlak: "Batería antiaérea",
        wikiIconSlotS: "Armas S",
        wikiIconSlotM: "Armas M",
        wikiIconSlotL: "Armas L",
        wikiIconSlotX: "Armas X",
        wikiIconSlotT: "Armas T",
        wikiIconSlotG: "Armas G",
        wikiIconSlotH: "Hangares (H)",
        wikiIconCombatComputer: "Ordenador de combate",
        wikiIconFleet: "Flota",
        wikiIconFleetPower: "Potencia de flota",
        wikiIconCommandLimit: "Límite de mando de flota",
        wikiIconNavalCapacity: "Capacidad naval",
        wikiIconCorvette: "Corbeta",
        wikiIconFrigate: "Fragata",
        wikiIconDestroyer: "Destructor",
        wikiIconCruiser: "Crucero",
        wikiIconBattleship: "Acorazado",
        wikiIconTitan: "Titán",
        wikiIconColossus: "Coloso",
        wikiIconMauler: "Macero",
        wikiIconWeaver: "Tejedor",
        wikiIconHarbinger: "Heraldo",
        wikiIconStinger: "Aguijón",
        wikiIconStarbase: "Base estelar",
        wikiIconDefensePlatform: "Plataforma de defensa",
        wikiIconIonCannon: "Cañón de iones",
        wikiIconSpaceCitadel: "Ciudadela del espacio profundo",
        wikiIconSpaceFauna: "Fauna espacial",
        wikiIconAlloys: "Aleaciones",
        wikiIconFood: "Comida",
        wikiIconTechnology: "Tecnología",
        wikiIconEdict: "Edictos",
        wikiIconOpinion: "Opinión",
        wikiIconTrust: "Confianza",
        wikiIconEnvoy: "Enviados",
        wikiIconFederation: "Federación",
    },
    en: {
        skipLink: "Skip to the archive",
        onlineStatus: "ONLINE",
        pageTitle: "Codex Ignis",
        introCopy: "Stellaris combat archive for the <a href=\"https://www.youtube.com/@IgnisStellaris\" target=\"_blank\" rel=\"noopener noreferrer\">@IgnisStellaris</a> YouTube channel. Forming admirals since 2200.",
        indexHeading: "INDEX",
        homeEntryTitle: "Home",
        searchLabel: "Search records",
        searchPlaceholder: "Search…",
        waitingRecords: "Waiting for archive records.",
        noRecordsToSearch: "There are no records to search yet.",
        noMatches: "No matches found.",
        matchesFound: (n) => `${n} record(s) found.`,
        imageMissing: (alt) => `Image not available: ${alt}`,
        noActiveEntriesIndex: "no active entries",
        introPrompt: "<span class=\"prompt\"><span aria-hidden=\"true\">›</span> Knowledge terminal / Home</span>",
        statusInitialized: "STATUS / INITIALIZED",
        statusActive: "RECORD / ACTIVE",
        emptyGlyph: "[ 00 ]",
        readyTitle: "The archive is ready.",
        welcomeHtml: `<br />
            Channel dedicated to Stellaris news, gameplay, guides and trivia, in Spanish.<br />
            <br />
            I usually cover the weekly dev diaries and stream on weekends with singleplayer and co-op runs. I also hunt achievements from time to time!<br />
            <br />
            I stream on YouTube <a href="https://www.youtube.com/@IgnisStellaris" target="_blank" rel="noopener noreferrer">@IgnisStellaris</a> and Twitch <a href="https://www.twitch.tv/ignisost" target="_blank" rel="noopener noreferrer">@IgnisOST</a><br />
            <br />
            📅 Stream schedule (Friday and Saturday)<br />
            🇪🇸 Spain 22:30<br />
            🇦🇷 Argentina 18:30<br />
            🇨🇱 Chile 18:30<br />
            🇨🇴 Colombia 16:30<br />
            🇵🇪 Peru 16:30<br />
            🇲🇽 Mexico 15:30<br />
            <br />
            Join the community Discord <a href="https://discord.com/invite/PE2vGqxZpz" target="_blank" rel="noopener noreferrer">here</a>.<br />
            <br />
            <strong><a href="#archivo">Wiki</a></strong>: Stellaris guides focused on combat: mechanical, biological, space fauna and special ship designs, and recommended fleets for each stage of the game and against the crises.<br />
            <br />
            <strong><a href="bingo.html">Bingo</a></strong>: Bingos of origins, civics, ethics, authorities, technologies and DLCs to mark what you have already played or challenge your friends. Download them as an image to share.<br />
            <br />
            <strong><a href="architect.html">Architect</a></strong>: Planet simulator. Plan the economy of a planet before building it, with districts, buildings, jobs, policies, edicts and modifiers taken from the game files. It works out production, upkeep, stability and build time, and saves your planets and empires.<br />
            <br />
            <strong><a href="tech-tree.html">Tech Tree</a></strong>: Every technology in the game by area, field and tier, with its requirements and everything it unlocks. Search for a technology, follow its chain of prerequisites and compare game versions.<br />
            <br />
            <strong><a href="testellaris.html">Testellaris</a></strong>: A Stellaris quiz with five difficulty tiers, lives and lifelines. The questions come from the game files and the wiki, and the best scores enter the hall of fame.`,
        footerText: "CODEX_IGNIS · dumping the knowledge base",
        documentDescription: "Personal Stellaris knowledge archive focused on combat and military strategy.",
        a11yOnlineStatus: "System online",
        a11yArchiveExplorer: "Archive explorer",
        a11yKnowledgeNav: "Knowledge navigation",
        a11yEntryCount: "Number of entries",
        a11yAdSlot: "Reserved advertising space",
        a11yLegalNav: "Legal information",
        a11yCloseImage: "Close image",
        a11yImageViewer: "Image viewer",
        a11yZoomImage: "Enlarge image",
        // T2607: words of the game concept icons of the articles (js/wiki-icons.js): tooltip and alt text.
        wikiIconUpkeep: "Upkeep",
        wikiIconProduction: "Production",
        wikiIconEfficiency: "Efficiency",
        wikiIconUpkeepChange: "Upkeep change",
        wikiIconHousing: "Housing",
        wikiIconAmenities: "Amenities",
        wikiIconStability: "Stability",
        wikiIconCrime: "Crime",
        wikiIconHappiness: "Happiness",
        wikiIconPop: "Pops",
        wikiIconPopUpkeep: "Pop upkeep",
        wikiIconJob: "Jobs",
        wikiIconUnemployed: "Unemployed",
        wikiIconBuildTime: "Build time",
        wikiIconBuildSpeed: "Build speed",
        wikiIconUpgrade: "Upgrade",
        wikiIconDistrict: "District",
        wikiIconZone: "Zone",
        wikiIconBuilding: "Building",
        wikiIconTradeValue: "Trade value",
        wikiIconEmpireModifier: "Empire modifier",
        wikiIconRuler: "Rulers",
        wikiIconSpecialist: "Specialists",
        wikiIconWorker: "Workers",
        wikiIconComplexDrone: "Complex drones",
        wikiIconSimpleDrone: "Simple drones",
        wikiIconCivilian: "Civilians",
        wikiIconSlave: "Slaves",
        wikiIconBioTrophy: "Bio-trophies",
        // T4802: military and diplomacy concepts (official game names).
        wikiIconHull: "Hull",
        wikiIconArmor: "Armor",
        wikiIconShield: "Shields",
        wikiIconEvasion: "Evasion",
        wikiIconSpeed: "Sublight speed",
        wikiIconCloaking: "Cloaking strength",
        wikiIconEnergyWeapon: "Energy weapons",
        wikiIconKineticWeapon: "Kinetic weapons",
        wikiIconExplosiveWeapon: "Explosive weapons",
        wikiIconStrikeCraft: "Strike craft",
        wikiIconPointDefense: "Point-defense",
        wikiIconFlak: "Flak battery",
        wikiIconSlotS: "S weapons",
        wikiIconSlotM: "M weapons",
        wikiIconSlotL: "L weapons",
        wikiIconSlotX: "X weapons",
        wikiIconSlotT: "T weapons",
        wikiIconSlotG: "G weapons",
        wikiIconSlotH: "Hangars (H)",
        wikiIconCombatComputer: "Combat computer",
        wikiIconFleet: "Fleet",
        wikiIconFleetPower: "Fleet power",
        wikiIconCommandLimit: "Fleet command limit",
        wikiIconNavalCapacity: "Naval capacity",
        wikiIconCorvette: "Corvette",
        wikiIconFrigate: "Frigate",
        wikiIconDestroyer: "Destroyer",
        wikiIconCruiser: "Cruiser",
        wikiIconBattleship: "Battleship",
        wikiIconTitan: "Titan",
        wikiIconColossus: "Colossus",
        wikiIconMauler: "Mauler",
        wikiIconWeaver: "Weaver",
        wikiIconHarbinger: "Harbinger",
        wikiIconStinger: "Stinger",
        wikiIconStarbase: "Starbase",
        wikiIconDefensePlatform: "Defense platform",
        wikiIconIonCannon: "Ion cannon",
        wikiIconSpaceCitadel: "Deep space citadel",
        wikiIconSpaceFauna: "Space fauna",
        wikiIconAlloys: "Alloys",
        wikiIconFood: "Food",
        wikiIconTechnology: "Technology",
        wikiIconEdict: "Edicts",
        wikiIconOpinion: "Opinion",
        wikiIconTrust: "Trust",
        wikiIconEnvoy: "Envoys",
        wikiIconFederation: "Federation",
    },
    jp: {
        skipLink: "アーカイブへスキップ",
        onlineStatus: "オンライン",
        pageTitle: "Codex Ignis",
        introCopy: "YouTubeチャンネル <a href=\"https://www.youtube.com/@IgnisStellaris\" target=\"_blank\" rel=\"noopener noreferrer\">@IgnisStellaris</a> のStellaris戦闘アーカイブ。2200年から提督を育成。",
        indexHeading: "目次",
        homeEntryTitle: "ホーム",
        searchLabel: "記録を検索",
        searchPlaceholder: "検索…",
        waitingRecords: "アーカイブの記録を待機中。",
        noRecordsToSearch: "検索できる記録はまだありません。",
        noMatches: "一致する項目はありません。",
        matchesFound: (n) => `${n}件の記録が見つかりました。`,
        imageMissing: (alt) => `画像を表示できません：${alt}`,
        noActiveEntriesIndex: "有効な項目なし",
        introPrompt: "<span class=\"prompt\"><span aria-hidden=\"true\">›</span> 知識ターミナル / ホーム</span>",
        statusInitialized: "ステータス / 初期化済み",
        statusActive: "記録 / アクティブ",
        emptyGlyph: "[ 00 ]",
        readyTitle: "アーカイブの準備が整いました。",
        welcomeHtml: `<br />
            Stellarisのニュース、ゲームプレイ、ガイド、豆知識をスペイン語でお届けするチャンネルです。<br />
            <br />
            毎週、開発日記を中心に取り上げており、週末にはシングルプレイや協力プレイの配信も行っています。たまに実績解除もやっています！<br />
            <br />
            YouTube <a href="https://www.youtube.com/@IgnisStellaris" target="_blank" rel="noopener noreferrer">@IgnisStellaris</a> と Twitch <a href="https://www.twitch.tv/ignisost" target="_blank" rel="noopener noreferrer">@IgnisOST</a> で配信しています。<br />
            <br />
            📅 配信スケジュール（金曜日・土曜日）<br />
            🇪🇸 スペイン 22:30<br />
            🇦🇷 アルゼンチン 18:30<br />
            🇨🇱 チリ 18:30<br />
            🇨🇴 コロンビア 16:30<br />
            🇵🇪 ペルー 16:30<br />
            🇲🇽 メキシコ 15:30<br />
            <br />
            コミュニティのDiscordサーバーには<a href="https://discord.com/invite/PE2vGqxZpz" target="_blank" rel="noopener noreferrer">こちら</a>から参加できます。<br />
            <br />
            <strong><a href="#archivo">Wiki</a></strong>：戦闘を中心としたStellarisのガイドです。機械艦・生体艦・宇宙動物・特殊艦の設計と、ゲームの各段階や危機に向けたおすすめの艦隊を紹介します。<br />
            <br />
            <strong><a href="bingo.html">ビンゴ</a></strong>：起源、国是、倫理観、統治形態、技術、DLCのビンゴです。プレイ済みのものをマークしたり、友達に挑戦してもらったりできます。画像としてダウンロードして共有できます。<br />
            <br />
            <strong><a href="architect.html">Architect</a></strong>：惑星シミュレーター。ゲームファイルから取得した区域、建造物、職業、政策、布告、補正を使って、建設する前に惑星の経済を計画できます。生産、維持費、安定度、建設時間を計算し、惑星と帝国を保存できます。<br />
            <br />
            <strong><a href="tech-tree.html">テクノロジーツリー</a></strong>：ゲーム内のすべての技術を分野・カテゴリー・ティア別に、必要条件とアンロックされるものとともに表示します。技術を検索し、前提条件のつながりをたどり、ゲームのバージョンを比較できます。<br />
            <br />
            <strong><a href="testellaris.html">Testellaris</a></strong>：5段階の難易度、ライフ、ヘルプがあるStellarisのクイズです。問題はゲームファイルとWikiから出題され、上位のスコアは殿堂に入ります。`,
        footerText: "CODEX_IGNIS · 知識ベースをダンプ中",
        documentDescription: "戦闘と軍事戦略に特化したStellarisの個人向け知識アーカイブ。",
        a11yOnlineStatus: "システム稼働中",
        a11yArchiveExplorer: "アーカイブ・エクスプローラー",
        a11yKnowledgeNav: "ナレッジナビゲーション",
        a11yEntryCount: "エントリー数",
        a11yAdSlot: "広告用の予約スペース",
        a11yLegalNav: "法的情報",
        a11yCloseImage: "画像を閉じる",
        a11yImageViewer: "画像ビューアー",
        a11yZoomImage: "画像を拡大",
        // T2607: words of the game concept icons of the articles (js/wiki-icons.js): tooltip and alt text.
        wikiIconUpkeep: "維持費",
        wikiIconProduction: "生産",
        wikiIconEfficiency: "効率",
        wikiIconUpkeepChange: "維持費の変化",
        wikiIconHousing: "住宅",
        wikiIconAmenities: "アメニティ",
        wikiIconStability: "安定度",
        wikiIconCrime: "犯罪",
        wikiIconHappiness: "幸福度",
        wikiIconPop: "人口",
        wikiIconPopUpkeep: "人口の維持費",
        wikiIconJob: "職業",
        wikiIconUnemployed: "失業者",
        wikiIconBuildTime: "建設時間",
        wikiIconBuildSpeed: "建設速度",
        wikiIconUpgrade: "アップグレード",
        wikiIconDistrict: "区域",
        wikiIconZone: "ゾーン",
        wikiIconBuilding: "建造物",
        wikiIconTradeValue: "交易価値",
        wikiIconEmpireModifier: "帝国修正",
        wikiIconRuler: "支配者",
        wikiIconSpecialist: "専門職",
        wikiIconWorker: "労働者",
        wikiIconComplexDrone: "複合ドローン",
        wikiIconSimpleDrone: "単純ドローン",
        wikiIconCivilian: "市民",
        wikiIconSlave: "奴隷",
        wikiIconBioTrophy: "生体トロフィー",
        // T4802: military and diplomacy concepts (official game names).
        wikiIconHull: "船体",
        wikiIconArmor: "装甲",
        wikiIconShield: "シールド",
        wikiIconEvasion: "回避",
        wikiIconSpeed: "亜光速移動速度",
        wikiIconCloaking: "クローク強度",
        wikiIconEnergyWeapon: "エネルギー兵器",
        wikiIconKineticWeapon: "実体弾兵器",
        wikiIconExplosiveWeapon: "爆発兵器",
        wikiIconStrikeCraft: "軍用機",
        wikiIconPointDefense: "迎撃",
        wikiIconFlak: "対空砲",
        wikiIconSlotS: "S兵器",
        wikiIconSlotM: "M兵器",
        wikiIconSlotL: "L兵器",
        wikiIconSlotX: "X兵器",
        wikiIconSlotT: "T兵器",
        wikiIconSlotG: "G兵器",
        wikiIconSlotH: "格納庫（H）",
        wikiIconCombatComputer: "戦闘コンピュータ",
        wikiIconFleet: "艦隊",
        wikiIconFleetPower: "艦隊戦力",
        wikiIconCommandLimit: "艦隊指揮上限",
        wikiIconNavalCapacity: "宇宙軍許容量",
        wikiIconCorvette: "コルベット",
        wikiIconFrigate: "フリゲート",
        wikiIconDestroyer: "駆逐艦",
        wikiIconCruiser: "巡洋艦",
        wikiIconBattleship: "戦艦",
        wikiIconTitan: "タイタン",
        wikiIconColossus: "コロッサス",
        wikiIconMauler: "モーラー",
        wikiIconWeaver: "ウィーヴァー",
        wikiIconHarbinger: "ハーヴィンジャー",
        wikiIconStinger: "スティンガー",
        wikiIconStarbase: "星系基地",
        wikiIconDefensePlatform: "防衛プラットフォーム",
        wikiIconIonCannon: "イオン砲",
        wikiIconSpaceCitadel: "深宇宙シタデル",
        wikiIconSpaceFauna: "宇宙動物",
        wikiIconAlloys: "合金",
        wikiIconFood: "食料",
        wikiIconTechnology: "テクノロジー",
        wikiIconEdict: "布告",
        wikiIconOpinion: "態度",
        wikiIconTrust: "信用",
        wikiIconEnvoy: "使節",
        wikiIconFederation: "連邦",
    },
};

addStrings(strings);
