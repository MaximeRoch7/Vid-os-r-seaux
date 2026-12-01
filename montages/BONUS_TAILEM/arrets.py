"""Vidéo bonus Old Tailem Town : la visite, arrêt par arrêt, dans l'ordre réel (numéros IMG).
Chaque arrêt : numéro de la CARTE (pas de la fiche), nom, ligne d'info (légende IMG_1823 ou fiche),
plans ('v1637' vidéo, 'p1636' photo, 'f1648' fiche photographiée), texte de voix off.
Un plan vidéo peut porter une durée max ('v1684:24') ; '!' = son d'origine gardé (musique désignée).
CH(...) = interlude carte : lots allumés pendant que la voix présente le quartier.
Sources des faits : fiches sur place (photos, transcrites dans fiches.json) ; les faits forts sont vérifiés
(voir SOURCES en bas)."""


def S(lot, name, info, clips, vo, **kw):
    return dict(type='stop', lot=lot, name=name, info=info, clips=clips.split(), vo=vo, **kw)


def CH(sub, lots, vo):
    return dict(type='map', sub=sub, lots=lots, vo=vo)


HOOK = ("Dans ce village, il y a une maison en bouse de vache, l'atelier d'un menuisier qui a ramé aux Jeux "
        "olympiques... et un cimetière de soixante-dix tombes où personne n'est enterré.")
INTRO = ("Bienvenue à Old Tailem Town, en Australie-Méridionale : plus de cent bâtiments de pionniers, ramenés de "
         "toute la région. Je les ai tous visités, dans l'ordre. Abonne-toi si tu suis le road trip, et on y va.")

TOUR = [
    CH('Donaldson Street', ['1', '2', '3', '4', '5', '6', '7', '8', '9', '11', '12'],
       "On entre par la gare de Murray Bridge, et on remonte Donaldson Street, la rue des commerces."),
    S('2', 'Hôpital', '1915 · Murray Bridge', 'p1636 v1637:14',
      "Premier arrêt, l'hôpital : une maison de Murray Bridge de 1915. Lits en fer, chariots, instruments... "
      "on n'a pas très envie d'être soigné ici."),
    S('3', 'Quincaillerie', 'Burfords · 1920', 'p1638 v1639:10',
      "La quincaillerie Burfords : des étagères jusqu'au plafond, des outils, des boîtes de peinture, des balances."),
    S('4', 'Armée du Salut', '1905 · ancienne école', 'v1640:7 p1641',
      "L'Armée du Salut, dans une ancienne école de 1905 : les bancs, l'harmonium, et deux officiers en uniforme "
      "au pupitre."),
    S('5', 'Boulangerie', '1920 · Langhorne Creek', 'v1642:9 v1643',
      "La boulangerie, avec ses bonbons, son tabac et sa réserve derrière : pétrin, balances, sacs de farine."),
    S('6', 'Bureau de poste', '1906 · gare de Cooke Plains', 'v1644:10 v1645 p1646',
      "Le bureau de poste, c'était un bâtiment de la gare de Cooke Plains. Dedans, le standard téléphonique, les "
      "casiers à lettres, la machine à écrire... et la cabine rouge devant."),
    S('7', 'Librairie', '1920 · maison de Finniss', 'v1647:9 f1648',
      "La librairie-papeterie. La fiche dit que les encyclopédies, c'était l'internet d'avant : tout y était "
      "rangé par ordre alphabétique."),
    S('8', 'Magasin de vélos', '1925 · abri de la gare', 'p1649 v1650:7 f1651',
      "Le magasin de vélos, dans l'ancien abri des allumeurs de lampes de la gare de Murray Bridge. Au début des "
      "années 1900, un vélo neuf coûtait environ trois mois de salaire."),
    S('9', 'Banque', '1910 · Murray Bridge', 'v1652:8 f1653',
      "La banque. En 1913 sortent les premiers billets australiens. Mais au début du siècle, presque tout le monde "
      "payait encore en pièces."),
    S('11', 'Modiste', "1906 · Nada's Millinery", 'v1654:8 f1655',
      "Chez la modiste, on ne sortait jamais sans chapeau. Il fallait parfois plusieurs essayages, et on y "
      "mettait des fleurs, des plumes... et même des oiseaux entiers."),
    S('12', 'Magasin de musique', '1958 · cabane de Meningie', 'v1656:9 f1657',
      "Le magasin de musique, avec son orgue. Avant la radio, le piano et l'orgue, c'était la musique de la maison."),
    S('13', 'Cimetière', 'Payneham · Murray Bridge', 'v1658 f1662',
      "Et voilà le cimetière promis. Plus de soixante-dix vraies pierres tombales, récupérées dans des cimetières "
      "de la région... mais personne n'est enterré dessous."),
    S('15', 'Église méthodiste', '1900 · Wolseley', 'v1659:9 v1660:6 f1661',
      "L'église méthodiste de Wolseley, construite en 1900. Elle a fait le voyage jusqu'ici sur un camion-plateau, "
      "en 1986."),
    CH('Drew Street', ['16', '17', '18', '19', '20', '21', '22'],
       "On passe dans Drew Street : l'école, et une rangée de boutiques venues d'un autre village de pionniers."),
    S('16', 'École', '1881 · Lillimur South, Victoria', 'v1663 p1668 v1664:12 v1667:6 f1665',
      "L'école de 1881, venue du Victoria. Un seul instituteur pour toutes les classes, parfois soixante enfants en "
      "même temps. Au tableau : douze pouces font un pied, vingt shillings font une livre."),
    S('17', 'Serre', 'réplique · Hackham', 'v1670 f1669',
      "La serre, une réplique. Elle vient, comme toute cette rangée, du village de pionniers de Hackham."),
    S('18', 'Boutiques de Hackham', 'outils à bois · années 1870', 'v1671:7 v1672 f1673',
      "Hackham avait son propre village de pionniers, fermé à la fin des années 1980. Old Tailem Town a racheté ses "
      "bâtiments en 1991 : ici, l'atelier des outils à bois."),
    S('19', 'Drapier', 'Hackham · 1976', 'v1674:7',
      "Le drapier, les tissus, les pelotes et les dentelles."),
    S('20', 'Horloger', 'Hackham · 1976', 'v1675:7',
      "L'horloger, des pendules partout..."),
    S('21', 'Gramophones', 'Talking Machine Parlor', 'v1676',
      "Et le salon des gramophones. Oui, c'est mon reflet dans la vitrine."),
    S('22', 'Forge', 'Alf Head · Hackham', 'v1677 f1678',
      "La forge d'Alf Head : soufflets, enclumes, et le foyer."),
    CH('Lewis Lane · les cottages', ['23', '24', '25', '100', '102', '81'],
       "Maintenant, les maisons. Et c'est là que ça devient étrange."),
    S('23', 'Cottage en bouse de vache', 'construit sur place en 1992', 'v1679 v1680:12 f1681',
      "Une maison en bouse de vache. Les murs : bouse et calcaire écrasé. Le sol : de la bouse séchée, à laquelle on "
      "mettait le feu, puis on le frottait aux feuilles d'eucalyptus pour qu'il brille comme du marbre. Et l'odeur ? "
      "La chaux tuait les bactéries."),
    S('24', 'Cottage en fûts de goudron', 'construit sur place en 1992', 'v1682:10 f1683',
      "À côté, une maison en fûts de goudron. On les ouvrait, on les aplatissait avec le rouleau compresseur de la "
      "route, et on clouait. Le recyclage, avant l'heure."),
    S('25', 'Ferme en pierre', 'construite sur place', 'v1684:24 f1691',
      "La ferme en pierre, avec son piano. En 1911, soixante-deux pour cent des maisons d'Australie-Méridionale "
      "étaient en pierre. Dans tout le pays : huit pour cent."),
    S('100', 'Cabane en planches', 'années 1850 · Neudorf', 'v1685:9 f1686',
      "Cette cabane en planches de 1850 vient des collines d'Adélaïde. Une seule pièce, pour une famille de douze "
      "personnes ou plus."),
    S('102', 'Remise à charrette', 'construite sur place', 'p1688 v1687',
      "La remise à charrette, et les veaux en plastique qui gardent l'enclos."),
    S('81', 'Cottage de Hahndorf', 'recréation · 1853', 'v1689:10 f1690',
      "Le cottage de la famille Jaensch, des luthériens arrivés de Prusse en 1838 après six mois de bateau. Ils "
      "s'installent à Hahndorf, le village allemand des collines d'Adélaïde."),
    CH('La ferme', ['82', '74', '83', '99', '27', '97', '98', '26'],
       "Derrière, toute une ferme : écuries, forge, hangars, laiterie... et l'abattoir."),
    S('82', 'Hangars de la ferme', 'construits sur place', 'v1692 f1693 p1694',
      "Les hangars : la vieille voiture, les écuries de ferme, et la forge de la ferme."),
    S('83', 'Hangar à outils', 'Coromandel Valley', 'v1695:7 v1705 f1710',
      "Le hangar à outils et ses machines agricoles. Les tracteurs arrivent dans les fermes au début des années 1900."),
    S('99', 'Laiterie', 'construite sur place', 'v1696:9 f1697 f1698',
      "La laiterie. Traire une vache à la main, c'était une demi-heure. Chaque matin, et pour chaque vache."),
    S('97', 'Abattoir', '1923 · Tailem Bend', 'v1699:5 f1700',
      "L'abattoir, de 1923, venu d'une ferme de Tailem Bend. Il a fallu quatre semaines pour le construire."),
    S('98', 'Maison à viande', 'White Hills', 'p1701 v1702 v1704:5 f1703',
      "La maison à viande, avec ses crochets en S et en J, chacun pour un usage. Et la palissade de la cour."),
    S('26', 'Hangar de tonte', 'construit sur place', 'v1706:10 f1707',
      "Le hangar de tonte. Le pays a longtemps vécu de la laine, et aujourd'hui encore, l'Australie en est le "
      "premier producteur mondial."),
    CH('Shepherds Drive', ['28', '29', '29A', '30', '75A', '75', '31', '84', '89', '34', '32'],
       "On repart vers Shepherds Drive : les pêcheurs, les pompiers, et un atelier qui cache une histoire olympique."),
    S('28', 'Hangars à machines', 'draisines et charrettes', 'v1708 v1709:7 v1711',
      "Des draisines sur les rails, des tas de planches, des machines sous un toit de branchages."),
    S('29', 'Maison du pêcheur', 'construite sur place en 1992', 'v1712:9 f1713',
      "La maison du pêcheur. Quand le Murray était à sec, l'eau de mer remontait le fleuve. Dans les années 1920, des "
      "dauphins ont même vécu autour de Tailem Bend."),
    S('29A', 'Sellerie', 'atelier de 1907 · Murray Bridge', 'v1714:10 f1715',
      "Et voilà l'histoire promise. Cet atelier, c'est celui de la famille Pfeiffer, menuisiers à Murray Bridge, "
      "qui fabriquaient des cercueils. Le fils, Wally, rameur, était dans le huit australien aux Jeux olympiques "
      "de Paris en 1924."),
    S('30', 'Caserne de pompiers', 'construite sur place', 'v1716:9 p1718 f1717',
      "La caserne de pompiers. Ici, les feux de brousse reviennent sept années sur dix. Le premier camion de Tailem "
      "Bend, en 1947, était une voiture privée transformée, et prêtée."),
    S('75A', 'Poêles et machines à laver', 'cabane des années 1950', 'v1719:8',
      "Les poêles et les machines à laver des années 1950."),
    S('75', 'Salon funéraire', 'bureau de 1910', 'v1720:12 f1721',
      "Le salon funéraire, avec l'établi et un cercueil. Pendant longtemps, ce sont les menuisiers qui servaient de "
      "croque-morts."),
    S('31', 'Forge', 'construite sur place', 'v1722:6',
      "Une autre forge, et ses outils au mur."),
    S('84', 'Les moteurs', "maison des moteurs de Milton", 'v1723:6 v1724 v1725:9 v1726 p1731',
      "Puis les hangars des moteurs : roues rouges, moteurs fixes, vieux camions, et cet engin orange."),
    S('34', "Cantine de l'ovale", 'Walkerville · 1920', 'v1727:7',
      "La cantine du terrain de sport, venue de Walkerville."),
    S('32', 'Cabane de vacances', 'recréation · années 1950', 'v1729:12 p1728 f1730',
      "Et une cabane de vacances des années cinquante. Après la guerre, les Australiens découvrent les congés : on "
      "construit sa cabane au bord de l'eau avec ce qu'on trouve, et on y revient chaque année."),
    CH('Magor Street', ['87', '35', '37', '38', '39', '40', '51A', '50A'],
       "Direction Magor Street : la technique. Téléphone, électricité, et les voitures."),
    S('91', 'Les camions de pompiers', 'exposition', 'v1732:6 v1733:7',
      "D'abord, une rangée de camions de pompiers rouges."),
    S('87', 'Central téléphonique', '1940-1978 · Springton', 'v1734:10 f1735 f1736',
      "Le central téléphonique automatique de Springton, en service de 1940 à 1978. Il reliait soixante-seize "
      "abonnés, sans aucune opératrice."),
    S('35', 'Centrale électrique', 'hangar Nissen · 1988', 'v1737:10 v1738',
      "La centrale électrique, dans un hangar Nissen en tôle arrondie, et une vieille moissonneuse."),
    S('37', 'Écuries', '1890 · Tepko', 'v1740 v1741:12 f1742',
      "Les écuries de 1890, venues de Tepko : des troncs taillés à la hache, tenus par du fil de fer. Assez de place "
      "pour une douzaine de chevaux."),
    S('38', "Voitures d'occasion", 'construit sur place', 'v1743 v1744',
      "Les voitures d'occasion. Disons... très d'occasion."),
    S('39', 'Garage', 'Tailem Town Garage', 'v1745:8 v1746',
      "Le garage, les pompes à essence, et les tracteurs d'occasion."),
    S('51A', 'Pièces détachées', 'construit sur place', 'v1747:10 v1748',
      "Le magasin de pièces détachées, couvert d'enseignes, et l'atelier de charrettes."),
    CH('Le chemin de fer', ['50', '49', '48', '47', '41', '41A', '43', '44', '42'],
       "Maintenant, la police, la prison, et la voie ferrée."),
    S('50', 'Poste de police', '1906 · Murray Bridge', 'v1750 p1749 v1751:9 f1752',
      "Le poste de police. En 1884, les deux premiers policiers de Tailem Bend vivaient sous une tente, et "
      "surveillaient une zone jusqu'à Lameroo, à cent cinquante kilomètres."),
    S('49', 'Prison', '1910 · Narrung', 'v1754:8',
      "La prison : une cellule, une planche pour dormir, et c'est tout."),
    S('48', 'Couturière', '1905 · Ashville', 'v1755:12 f1756',
      "La maison de la couturière, de 1905, qui a servi de maison de gardien à Ashville."),
    S('47', 'Cabane des trappeurs', 'construite sur place en 1993', 'v1757:12 f1758',
      "La cabane des trappeurs. Les lapins, introduits pour la chasse, deviennent une invasion. Entre 1870 et 1970, "
      "plus de vingt milliards de lapins ont été piégés ou empoisonnés dans le sud-est de l'Australie."),
    S('41', 'Cottage des jumeaux Martin', '1910 · Murray Bridge', 'v1759:12 f1760',
      "Le cottage des jumeaux Martin, Ern et Garn. En 1934, ils l'ont déplacé d'un seul bloc, sur une remorque "
      "qu'ils avaient fabriquée eux-mêmes avec une vieille moissonneuse."),
    S('41A', "Maison de l'allumeur de lampes", 'Tailem Bend', 'v1761 f1762',
      "La maison de l'allumeur de lampes. Seul, sur un tricycle à pédales, il entretenait les signaux sur plus de "
      "quarante kilomètres de voie."),
    S('43', 'Gare de Peake', '1906', 'v1763:7 v1764:9 f1765',
      "La gare de Peake. Elle a d'abord porté le nom de Polly's Well, le puits du village, avant que la ville soit "
      "rebaptisée Peake en 1907."),
    S('44', 'Remise des lampes', 'Tailem Bend', 'v1766',
      "La remise des lampes : les bidons de pétrole pour les signaux."),
    S('42', 'Hangar des draisines', '1906 · Tailem Bend', 'v1767 f1768',
      "Et le hangar des draisines à moteur, arrivées sur les rails d'Australie-Méridionale en 1910."),
    CH('Head Street', ['52', '52A', '57A', '53', '54', '55', '56', '57', '58', '59', '60', '61', '64'],
       "On arrive dans Head Street, la plus belle rue du village."),
    S('52', 'England Manor', '1905 · Bordertown', 'v1769:12 f1770',
      "La maison de la famille England, de Bordertown : un couple et ses dix enfants. Le père part à la guerre en "
      "1916, pendant que sa femme attend leur neuvième."),
    S('52A', 'Caravanes', 'construit sur place', 'p1771 f1772',
      "À côté, les caravanes. La première construite en Australie-Méridionale l'a été dans les années 1920, dans la "
      "Barossa."),
    S('57A', 'Magasin de jouets', 'construit sur place en 2014', 'v1773:9 f1774',
      "Le magasin de jouets : Dinky Toys, Meccano, chevaux à bascule et maisons de poupée."),
    S('53', 'Cobb & Co', 'recréation · Hackham', 'v1775:7 p1777 f1776',
      "Le bureau des diligences Cobb and Co. Pour aller d'Adélaïde à Melbourne, on roulait à douze kilomètres "
      "heure, quatre-vingts kilomètres par jour quand tout allait bien."),
    S('55', 'Pharmacie et dentiste', '1890 · Serviceton', 'v1778:12 f1779 f1780',
      "La pharmacie et le dentiste. Les remèdes de l'époque : du chloroforme contre le hoquet, des cigarettes contre "
      "l'asthme, et de l'opium contre la fièvre. Certains se sont révélés mortels."),
    S('57', 'Boucherie', '1890 · Serviceton', 'v1781:8 f1782',
      "La boucherie : les crochets, la balance, et la vitrine."),
    S('58', 'Barbier', '1890 · Serviceton', 'v1783:8 f1784',
      "Le barbier, qui faisait aussi tabac. Soixante-cinq heures de travail par semaine, quand la moyenne était de "
      "quarante-quatre."),
    S('59', 'Notaire', 'remise de 1906 · Murray Bridge', 'v1785:7 f1787',
      "Le cabinet d'avocats. En Australie-Méridionale, les femmes n'ont pu exercer le droit qu'à partir de 1911."),
    S('60', 'Cordonnier', 'Tailem Bend', 'v1788',
      "Le cordonnier, ses formes à chaussures, et son cirage."),
    S('61', 'Imprimerie', 'construite sur place', 'v1789:9 f1790',
      "L'imprimerie et ses presses."),
    S('64', 'Hôtel Bent Elbow', '1918 · Lameroo', 'p1792 v1791:20',
      "Et l'hôtel. À partir de 1916, les bars ferment à dix-huit heures. Et derrière le comptoir, une femme ne "
      "pouvait servir que si elle était de la famille du patron. Si tu passes un jour par Tailem Bend, enregistre "
      "la vidéo : elle te servira de guide."),
    CH('Jaensch Street', ['76', '77', '78', '79', '80', '67', '68', '69', '94A', '93', '92', '92A'],
       "Dernier quartier : le hall, le cinéma, la radio... et le tram."),
    S('73', 'Wagons de voyageurs', 'Railways 1925', 'v1793:7 p1794',
      "Les wagons de voyageurs, et un vieux bateau."),
    S('76', 'Hall de Lillimur', '1883 · Lillimur South', 'v1795!:12 v1796! f1797',
      "Le hall de 1883. Ses matériaux sont arrivés par bateau jusqu'à Kingston, puis en train, puis en chariot.",
      music=True),
    S('77', 'Musée du cinéma', '1900 · école de Mil-Lel', 'v1798:5 v1800:9 f1801',
      "Le musée du cinéma. Le premier long métrage de l'histoire a été tourné ici, en Australie, en 1906 : The Story "
      "of the Kelly Gang."),
    S('78', 'Primeur', 'Tailem Bend', 'v1802:9',
      "Le primeur, et sa vieille voiture verte."),
    S('79', 'Boucherie', 'salle de secours · 1890', 'v1803:8 f1804',
      "Une autre boucherie. Et la sciure par terre, c'était pour absorber le sang."),
    S('80', 'Magasin de radios', '1906 · Murray Bridge', 'v1805!:12 f1806',
      "Le magasin de radios. À la radio, l'accent australien n'était accepté... que dans les comédies légères.",
      music=True),
    S('67', 'Bureau de recrutement', '1912 · Tailem Bend', 'v1807:8 f1808',
      "Le bureau de recrutement de la Première Guerre mondiale. Quatre cent seize mille volontaires, et plus de "
      "soixante mille morts."),
    S('68', 'Garage', 'construit sur place', 'v1809:8 p1814 f1810',
      "Le garage. Avant la route goudronnée, aller de Tailem Bend à Adélaïde prenait entre huit et douze heures."),
    S('69', 'Magasin général', 'Hackham', 'v1811:9 f1812 p1813',
      "Le magasin général et son salon de thé."),
    S('94A', 'Bureau du conseil', 'cabane de 1950', 'v1815:8 f1816',
      "Le bureau du conseil. Ici, les conseillers municipaux n'étaient pas payés... jusqu'en 1999."),
    S('93', 'Gare de Monarto South', '1886', 'v1817:12 f1819',
      "La gare de Monarto South, devenue un musée de trains miniatures. Menacée de démolition, elle a été sauvée par "
      "les habitants et transportée ici d'un seul bloc, en 1994."),
    S('92', 'Fils barbelés', 'collection', 'v1818:7 f1820',
      "Une collection de fils barbelés, rassemblée par Bob Dobbins, un fermier de Port Lincoln."),
    S('92A', 'Tram 374 de Glenelg', 'en service dès 1929', 'v1821:12 f1822',
      "Et pour finir, le tram 374, qui a roulé entre Adélaïde et la plage de Glenelg de 1929 à 2006."),
]

OUTRO = ("Voilà, tout Old Tailem Town. Si tu as tenu jusqu'ici, like la vidéo, et partage-la à quelqu'un qui adore "
         "les vieilles choses. Dis-moi en commentaire : tu aurais vécu dans quelle maison ? La suite du road trip "
         "vers Melbourne, c'est dans les vidéos du jour.")

# rappel de la promesse du hook, vers le milieu (avant la maison en bouse : arrêt 23 ; avant l'atelier : arrêt 29A)
SOURCES = {
    '13': 'fiche IMG_1662 (plus de 70 pierres tombales authentiques, aucune sépulture)',
    '15': 'fiche IMG_1661 (camion-plateau, 1986)',
    '23': 'fiche IMG_1681',
    '25': 'SA History Hub, Building Materials (recensement 1911 : 62 % / 8 %)',
    '29': "Lakes Need Water, « Dolphin at Tailem Bend » (1926) ; la fiche dit « début des années 1900 »",
    '29A': 'fiche IMG_1715 + rowinghistory-aus.info (W H Pfeiffer, place 6, huit de 1924)',
    '47': 'ABC News 2024 + Labour History Melbourne + PIRSA (20 milliards, 1870-1970)',
    '53': 'fiche IMG_1776 + outbackpioneers (12 km/h, 80 km/jour)',
    '64': "SA Archives « Barmaids » (Licensing Act 1908) ; Six o'clock closing SA mars 1916",
    '77': 'UNESCO Mémoire du monde (Kelly Gang 1906)',
    '92A': 'fiche IMG_1822 (1929-2006) + adelaideaz.com ; la légende dit « 1929-2015 » : non retenu',
    '93': 'fiche IMG_1819 (sauvée, déplacée d\'un bloc en 1994) ; Wikipedia confirme la conservation à Tailem',
    '94A': 'fiche IMG_1816 seulement (conseillers non payés jusqu\'en 1999) : non revérifié',
}
