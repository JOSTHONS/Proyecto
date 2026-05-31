/**
 * Catálogo de dispositivos.
 *
 * Niveles:
 *   tipo (iPhone, iPad, etc.)
 *   └── marcas[]
 *       └── modelos[]    (modelo comercial: "iPhone 13 Pro")
 *
 * Adicional, para Apple:
 *   modelo comercial → números de modelo[]  (A2483, A2636, A2638, ...)
 *
 * Última revisión: 2026-05.
 */

window.CATALOGO_DISPOSITIVOS = {
  iPhone: {
    marcas: ['Apple'],
    modelos: {
      'Apple': [
        'iPhone 5','iPhone 5c','iPhone 5s',
        'iPhone 6','iPhone 6 Plus','iPhone 6s','iPhone 6s Plus',
        'iPhone SE (1ª gen, 2016)',
        'iPhone 7','iPhone 7 Plus','iPhone 8','iPhone 8 Plus',
        'iPhone X','iPhone XR','iPhone XS','iPhone XS Max',
        'iPhone 11','iPhone 11 Pro','iPhone 11 Pro Max',
        'iPhone SE (2ª gen, 2020)',
        'iPhone 12 mini','iPhone 12','iPhone 12 Pro','iPhone 12 Pro Max',
        'iPhone 13 mini','iPhone 13','iPhone 13 Pro','iPhone 13 Pro Max',
        'iPhone SE (3ª gen, 2022)',
        'iPhone 14','iPhone 14 Plus','iPhone 14 Pro','iPhone 14 Pro Max',
        'iPhone 15','iPhone 15 Plus','iPhone 15 Pro','iPhone 15 Pro Max',
        'iPhone 16','iPhone 16 Plus','iPhone 16 Pro','iPhone 16 Pro Max','iPhone 16e',
        'Otro modelo (especificar)',
      ],
    },
  },
  iPad: {
    marcas: ['Apple'],
    modelos: {
      'Apple': [
        'iPad mini 4','iPad mini 5 (2019)','iPad mini 6 (2021)','iPad mini 7 (2024)',
        'iPad Air 2','iPad Air 3 (2019)','iPad Air 4 (2020)','iPad Air 5 (2022)',
        'iPad Air M2 11" (2024)','iPad Air M2 13" (2024)',
        'iPad (5ª gen, 2017)','iPad (6ª gen, 2018)','iPad (7ª gen, 2019)',
        'iPad (8ª gen, 2020)','iPad (9ª gen, 2021)','iPad (10ª gen, 2022)',
        'iPad (11ª gen, 2025)',
        'iPad Pro 11" (1ª gen, 2018)','iPad Pro 11" (2ª gen, 2020)',
        'iPad Pro 11" (3ª gen, 2021)','iPad Pro 11" (4ª gen, 2022)',
        'iPad Pro 11" M4 (2024)',
        'iPad Pro 12.9" (2ª gen, 2017)','iPad Pro 12.9" (3ª gen, 2018)',
        'iPad Pro 12.9" (4ª gen, 2020)','iPad Pro 12.9" (5ª gen, 2021)',
        'iPad Pro 12.9" (6ª gen, 2022)','iPad Pro 13" M4 (2024)',
        'Otro modelo (especificar)',
      ],
    },
  },
  Mac: {
    marcas: ['Apple'],
    modelos: {
      'Apple': [
        'MacBook Air 11" (2015)','MacBook Air 13" (2015-2017)',
        'MacBook Air 13" (2018-2019) Intel','MacBook Air 13" (2020) Intel',
        'MacBook Air 13" M1 (2020)','MacBook Air 13" M2 (2022)',
        'MacBook Air 15" M2 (2023)','MacBook Air 13" M3 (2024)',
        'MacBook Air 15" M3 (2024)','MacBook Air 13" M4 (2025)','MacBook Air 15" M4 (2025)',
        'MacBook Pro 13" (2016-2019) Intel','MacBook Pro 13" (2020) Intel',
        'MacBook Pro 13" M1 (2020)','MacBook Pro 13" M2 (2022)',
        'MacBook Pro 14" M1 Pro/Max (2021)','MacBook Pro 14" M2 Pro/Max (2023)',
        'MacBook Pro 14" M3 (2023)','MacBook Pro 14" M3 Pro/Max (2023)',
        'MacBook Pro 14" M4 (2024)','MacBook Pro 14" M4 Pro/Max (2024)',
        'MacBook Pro 15" (2016-2019) Intel','MacBook Pro 16" (2019) Intel',
        'MacBook Pro 16" M1 Pro/Max (2021)','MacBook Pro 16" M2 Pro/Max (2023)',
        'MacBook Pro 16" M3 Pro/Max (2023)','MacBook Pro 16" M4 Pro/Max (2024)',
        'iMac 21.5" (2015-2019) Intel','iMac 27" (2015-2020) Intel',
        'iMac 24" M1 (2021)','iMac 24" M3 (2023)','iMac 24" M4 (2024)',
        'Mac mini (2014-2018) Intel','Mac mini M1 (2020)',
        'Mac mini M2 / M2 Pro (2023)','Mac mini M4 / M4 Pro (2024)',
        'Mac Studio M1 Max/Ultra (2022)','Mac Studio M2 Max/Ultra (2023)',
        'Mac Studio M4 Max/Ultra (2025)',
        'Mac Pro (2013) "trash can"','Mac Pro (2019) Intel','Mac Pro M2 Ultra (2023)',
        'Otro modelo (especificar)',
      ],
    },
  },
  Watch: {
    marcas: ['Apple'],
    modelos: {
      'Apple': [
        'Apple Watch (1ª gen, 2015)','Apple Watch Series 1','Apple Watch Series 2',
        'Apple Watch Series 3','Apple Watch Series 4','Apple Watch Series 5',
        'Apple Watch SE (1ª gen, 2020)','Apple Watch Series 6','Apple Watch Series 7',
        'Apple Watch SE (2ª gen, 2022)','Apple Watch Series 8','Apple Watch Ultra',
        'Apple Watch Series 9','Apple Watch Ultra 2','Apple Watch Series 10',
        'Otro modelo (especificar)',
      ],
    },
  },
  AirPods: {
    marcas: ['Apple'],
    modelos: {
      'Apple': [
        'AirPods (1ª gen)','AirPods (2ª gen)','AirPods (3ª gen)',
        'AirPods 4','AirPods 4 con ANC',
        'AirPods Pro (1ª gen)','AirPods Pro 2 (Lightning)','AirPods Pro 2 (USB-C)',
        'AirPods Max (Lightning)','AirPods Max (USB-C)',
        'Otro modelo (especificar)',
      ],
    },
  },
  Android: {
    marcas: ['Samsung','Xiaomi','Motorola','Huawei','Honor','Oppo','Realme','Nokia','Otro'],
    modelos: {
      'Samsung': [
        'Galaxy S20','Galaxy S20+','Galaxy S20 Ultra','Galaxy S20 FE',
        'Galaxy S21','Galaxy S21+','Galaxy S21 Ultra','Galaxy S21 FE',
        'Galaxy S22','Galaxy S22+','Galaxy S22 Ultra',
        'Galaxy S23','Galaxy S23+','Galaxy S23 Ultra','Galaxy S23 FE',
        'Galaxy S24','Galaxy S24+','Galaxy S24 Ultra','Galaxy S24 FE',
        'Galaxy S25','Galaxy S25+','Galaxy S25 Ultra',
        'Galaxy A15','Galaxy A25','Galaxy A35','Galaxy A55',
        'Galaxy A14','Galaxy A24','Galaxy A34','Galaxy A54',
        'Galaxy A50','Galaxy A51','Galaxy A52','Galaxy A53',
        'Galaxy A22','Galaxy A32',
        'Galaxy Note 10','Galaxy Note 10+','Galaxy Note 20','Galaxy Note 20 Ultra',
        'Galaxy Z Flip 3','Galaxy Z Flip 4','Galaxy Z Flip 5','Galaxy Z Flip 6',
        'Galaxy Z Fold 3','Galaxy Z Fold 4','Galaxy Z Fold 5','Galaxy Z Fold 6',
        'Otro modelo (especificar)',
      ],
      'Xiaomi': [
        'Redmi Note 8','Redmi Note 8 Pro','Redmi Note 9','Redmi Note 9 Pro','Redmi Note 9S',
        'Redmi Note 10','Redmi Note 10 Pro','Redmi Note 10S',
        'Redmi Note 11','Redmi Note 11 Pro','Redmi Note 11S',
        'Redmi Note 12','Redmi Note 12 Pro','Redmi Note 12 Pro+',
        'Redmi Note 13','Redmi Note 13 Pro','Redmi Note 13 Pro+',
        'Redmi Note 14','Redmi Note 14 Pro',
        'Redmi 9','Redmi 10','Redmi 12','Redmi 13','Redmi A3',
        'Mi 10','Mi 11','Mi 12','Mi 13',
        'Xiaomi 13','Xiaomi 13 Pro','Xiaomi 13 Ultra',
        'Xiaomi 14','Xiaomi 14 Pro','Xiaomi 14 Ultra','Xiaomi 15','Xiaomi 15 Pro',
        'POCO X3 Pro','POCO X4 Pro','POCO X5 Pro','POCO X6 Pro',
        'POCO F3','POCO F4','POCO F5','POCO F6',
        'POCO M3','POCO M4 Pro','POCO M5','POCO M6',
        'Otro modelo (especificar)',
      ],
      'Motorola': [
        'Moto G8','Moto G9','Moto G10','Moto G20','Moto G30','Moto G50',
        'Moto G54','Moto G60','Moto G71','Moto G72','Moto G84','Moto G85',
        'Moto E7','Moto E20','Moto E22','Moto E32','Moto E40',
        'Motorola Edge 20','Motorola Edge 30','Motorola Edge 40','Motorola Edge 40 Pro',
        'Motorola Edge 50','Motorola Edge 50 Pro',
        'Motorola Razr 40','Motorola Razr 40 Ultra',
        'Motorola Razr 50','Motorola Razr 50 Ultra',
        'Otro modelo (especificar)',
      ],
      'Huawei': [
        'P30','P30 Pro','P40','P40 Pro','P50','P50 Pro','P60','P60 Pro',
        'Mate 30 Pro','Mate 40 Pro','Mate 50 Pro',
        'Nova 7','Nova 9','Nova 10','Nova 11','Nova 12',
        'Y9','Y7','Y5',
        'Otro modelo (especificar)',
      ],
      'Honor': [
        'Honor 50','Honor 70','Honor 80','Honor 90','Honor 100',
        'Honor Magic 5','Honor Magic 6',
        'Honor X8','Honor X9','Honor X9b',
        'Otro modelo (especificar)',
      ],
      'Oppo': [
        'Reno 5','Reno 6','Reno 7','Reno 8','Reno 10','Reno 11','Reno 12',
        'A53','A54','A57','A77','A78','A98',
        'Find X3','Find X5','Find X6','Find X7',
        'Otro modelo (especificar)',
      ],
      'Realme': [
        'Realme 8','Realme 9','Realme 10','Realme 11','Realme 12',
        'Realme C25','Realme C30','Realme C35','Realme C53','Realme C55',
        'Realme GT','Realme GT2','Realme GT Neo',
        'Otro modelo (especificar)',
      ],
      'Nokia': [
        'Nokia G10','Nokia G20','Nokia G21','Nokia G42','Nokia G60',
        'Nokia X10','Nokia X20','Nokia X30',
        'Nokia C21','Nokia C22','Nokia C32',
        'Otro modelo (especificar)',
      ],
      'Otro': ['Otro modelo (especificar)'],
    },
  },
  Otro: {
    marcas: ['Otro'],
    modelos: { 'Otro': ['Otro modelo (especificar)'] },
  },
};

/**
 * Mapeo de modelo comercial Apple → variantes regionales (números de modelo A####).
 * Cada modelo tiene varias variantes según el mercado donde se vendió.
 */
window.NUMEROS_MODELO_APPLE = {
  // iPhone
  'iPhone 5': ['A1428','A1429','A1442'],
  'iPhone 5c': ['A1456','A1507','A1516','A1526','A1529','A1532'],
  'iPhone 5s': ['A1453','A1457','A1518','A1528','A1530','A1533'],
  'iPhone 6': ['A1549','A1586','A1589'],
  'iPhone 6 Plus': ['A1522','A1524','A1593'],
  'iPhone 6s': ['A1633','A1688','A1700'],
  'iPhone 6s Plus': ['A1634','A1687','A1699'],
  'iPhone SE (1ª gen, 2016)': ['A1662','A1723','A1724'],
  'iPhone 7': ['A1660','A1778','A1779','A1780'],
  'iPhone 7 Plus': ['A1661','A1784','A1785','A1786'],
  'iPhone 8': ['A1863','A1905','A1906'],
  'iPhone 8 Plus': ['A1864','A1897','A1898'],
  'iPhone X': ['A1865','A1901','A1902'],
  'iPhone XR': ['A1984','A2105','A2106','A2107'],
  'iPhone XS': ['A1920','A2097','A2098','A2099','A2100'],
  'iPhone XS Max': ['A1921','A2101','A2102','A2103','A2104'],
  'iPhone 11': ['A2111','A2221','A2223'],
  'iPhone 11 Pro': ['A2160','A2215','A2217'],
  'iPhone 11 Pro Max': ['A2161','A2218','A2220'],
  'iPhone SE (2ª gen, 2020)': ['A2275','A2296','A2298'],
  'iPhone 12 mini': ['A2176','A2398','A2399','A2400'],
  'iPhone 12': ['A2172','A2402','A2403','A2404'],
  'iPhone 12 Pro': ['A2341','A2406','A2407','A2408'],
  'iPhone 12 Pro Max': ['A2342','A2410','A2411','A2412'],
  'iPhone 13 mini': ['A2481','A2626','A2628','A2629','A2630'],
  'iPhone 13': ['A2482','A2631','A2633','A2634','A2635'],
  'iPhone 13 Pro': ['A2483','A2636','A2638','A2639','A2640'],
  'iPhone 13 Pro Max': ['A2484','A2641','A2643','A2644','A2645'],
  'iPhone SE (3ª gen, 2022)': ['A2595','A2782','A2783','A2784','A2785'],
  'iPhone 14': ['A2649','A2881','A2882','A2883','A2884'],
  'iPhone 14 Plus': ['A2632','A2885','A2886','A2887','A2888'],
  'iPhone 14 Pro': ['A2650','A2889','A2890','A2891','A2892'],
  'iPhone 14 Pro Max': ['A2651','A2893','A2894','A2895','A2896'],
  'iPhone 15': ['A2846','A3089','A3090','A3092'],
  'iPhone 15 Plus': ['A2847','A3093','A3094','A3096'],
  'iPhone 15 Pro': ['A2848','A3101','A3102','A3104'],
  'iPhone 15 Pro Max': ['A2849','A3105','A3106','A3108'],
  'iPhone 16': ['A3081','A3287','A3288','A3290'],
  'iPhone 16 Plus': ['A3082','A3291','A3292','A3294'],
  'iPhone 16 Pro': ['A3083','A3295','A3296','A3298'],
  'iPhone 16 Pro Max': ['A3084','A3299','A3300','A3302'],
  'iPhone 16e': ['A3408','A3409'],

  // iPad mini
  'iPad mini 4': ['A1538','A1550'],
  'iPad mini 5 (2019)': ['A2124','A2125','A2126','A2133'],
  'iPad mini 6 (2021)': ['A2567','A2568','A2569'],
  'iPad mini 7 (2024)': ['A2993','A2995','A2996'],

  // iPad Air
  'iPad Air 2': ['A1566','A1567'],
  'iPad Air 3 (2019)': ['A2152','A2123','A2153','A2154'],
  'iPad Air 4 (2020)': ['A2316','A2324','A2325','A2072'],
  'iPad Air 5 (2022)': ['A2588','A2589','A2591'],
  'iPad Air M2 11" (2024)': ['A2902','A2903','A2904'],
  'iPad Air M2 13" (2024)': ['A2898','A2899','A2900'],

  // iPad base
  'iPad (5ª gen, 2017)': ['A1822','A1823'],
  'iPad (6ª gen, 2018)': ['A1893','A1954'],
  'iPad (7ª gen, 2019)': ['A2197','A2200','A2198'],
  'iPad (8ª gen, 2020)': ['A2270','A2428','A2429','A2430'],
  'iPad (9ª gen, 2021)': ['A2602','A2603','A2604','A2605'],
  'iPad (10ª gen, 2022)': ['A2696','A2757','A2777'],
  'iPad (11ª gen, 2025)': ['A3354','A3355'],

  // iPad Pro 11"
  'iPad Pro 11" (1ª gen, 2018)': ['A1980','A2013','A1934'],
  'iPad Pro 11" (2ª gen, 2020)': ['A2228','A2068','A2230'],
  'iPad Pro 11" (3ª gen, 2021)': ['A2377','A2459','A2301','A2460'],
  'iPad Pro 11" (4ª gen, 2022)': ['A2759','A2435','A2761','A2762'],
  'iPad Pro 11" M4 (2024)': ['A2836','A2837','A3006'],

  // iPad Pro 12.9 / 13
  'iPad Pro 12.9" (2ª gen, 2017)': ['A1670','A1671','A1821'],
  'iPad Pro 12.9" (3ª gen, 2018)': ['A1876','A2014','A1895'],
  'iPad Pro 12.9" (4ª gen, 2020)': ['A2229','A2069','A2232'],
  'iPad Pro 12.9" (5ª gen, 2021)': ['A2378','A2461','A2379','A2462'],
  'iPad Pro 12.9" (6ª gen, 2022)': ['A2436','A2764','A2437','A2766'],
  'iPad Pro 13" M4 (2024)': ['A2925','A2926','A3007'],

  // MacBook Air
  'MacBook Air 11" (2015)': ['A1465'],
  'MacBook Air 13" (2015-2017)': ['A1466'],
  'MacBook Air 13" (2018-2019) Intel': ['A1932'],
  'MacBook Air 13" (2020) Intel': ['A2179'],
  'MacBook Air 13" M1 (2020)': ['A2337'],
  'MacBook Air 13" M2 (2022)': ['A2681'],
  'MacBook Air 15" M2 (2023)': ['A2941'],
  'MacBook Air 13" M3 (2024)': ['A3113'],
  'MacBook Air 15" M3 (2024)': ['A3114'],
  'MacBook Air 13" M4 (2025)': ['A3240'],
  'MacBook Air 15" M4 (2025)': ['A3241'],

  // MacBook Pro
  'MacBook Pro 13" (2016-2019) Intel': ['A1706','A1708','A1989'],
  'MacBook Pro 13" (2020) Intel': ['A2251','A2289'],
  'MacBook Pro 13" M1 (2020)': ['A2338'],
  'MacBook Pro 13" M2 (2022)': ['A2338'],
  'MacBook Pro 14" M1 Pro/Max (2021)': ['A2442'],
  'MacBook Pro 14" M2 Pro/Max (2023)': ['A2779'],
  'MacBook Pro 14" M3 (2023)': ['A2918'],
  'MacBook Pro 14" M3 Pro/Max (2023)': ['A2918','A2992'],
  'MacBook Pro 14" M4 (2024)': ['A3112'],
  'MacBook Pro 14" M4 Pro/Max (2024)': ['A3401'],
  'MacBook Pro 15" (2016-2019) Intel': ['A1707','A1990'],
  'MacBook Pro 16" (2019) Intel': ['A2141'],
  'MacBook Pro 16" M1 Pro/Max (2021)': ['A2485'],
  'MacBook Pro 16" M2 Pro/Max (2023)': ['A2780'],
  'MacBook Pro 16" M3 Pro/Max (2023)': ['A2991'],
  'MacBook Pro 16" M4 Pro/Max (2024)': ['A3403'],

  // iMac, Mac mini, Studio, Pro
  'iMac 21.5" (2015-2019) Intel': ['A1418','A2116'],
  'iMac 27" (2015-2020) Intel': ['A1419','A2115'],
  'iMac 24" M1 (2021)': ['A2438','A2439'],
  'iMac 24" M3 (2023)': ['A2873','A2874'],
  'iMac 24" M4 (2024)': ['A3258','A3259'],
  'Mac mini (2014-2018) Intel': ['A1347','A1993'],
  'Mac mini M1 (2020)': ['A2348'],
  'Mac mini M2 / M2 Pro (2023)': ['A2686','A2816'],
  'Mac mini M4 / M4 Pro (2024)': ['A2843','A2844'],
  'Mac Studio M1 Max/Ultra (2022)': ['A2615'],
  'Mac Studio M2 Max/Ultra (2023)': ['A2901'],
  'Mac Studio M4 Max/Ultra (2025)': ['A3138'],
  'Mac Pro (2013) "trash can"': ['A1481'],
  'Mac Pro (2019) Intel': ['A1991','A2304'],
  'Mac Pro M2 Ultra (2023)': ['A2786','A2787'],

  // Apple Watch
  'Apple Watch (1ª gen, 2015)': ['A1553','A1554'],
  'Apple Watch Series 1': ['A1802','A1803'],
  'Apple Watch Series 2': ['A1757','A1758'],
  'Apple Watch Series 3': ['A1858','A1859','A1860','A1861'],
  'Apple Watch Series 4': ['A1977','A1978','A2007','A2008'],
  'Apple Watch Series 5': ['A2092','A2093','A2094','A2095'],
  'Apple Watch SE (1ª gen, 2020)': ['A2351','A2352','A2353','A2354','A2355','A2356'],
  'Apple Watch Series 6': ['A2291','A2292','A2293','A2294','A2375','A2376'],
  'Apple Watch Series 7': ['A2473','A2474','A2475','A2476','A2477','A2478'],
  'Apple Watch SE (2ª gen, 2022)': ['A2722','A2723','A2725','A2726','A2727','A2729'],
  'Apple Watch Series 8': ['A2770','A2771','A2772','A2773','A2774','A2775'],
  'Apple Watch Ultra': ['A2622','A2684'],
  'Apple Watch Series 9': ['A2978','A2980','A2982','A2986'],
  'Apple Watch Ultra 2': ['A2986'],
  'Apple Watch Series 10': ['A3009','A3010','A3011'],

  // AirPods
  'AirPods (1ª gen)': ['A1722','A1523','A1602'],
  'AirPods (2ª gen)': ['A2031','A2032','A1602'],
  'AirPods (3ª gen)': ['A2564','A2565','A2566'],
  'AirPods 4': ['A3053','A3054','A3055'],
  'AirPods 4 con ANC': ['A3056','A3057','A3058'],
  'AirPods Pro (1ª gen)': ['A2083','A2084','A2190'],
  'AirPods Pro 2 (Lightning)': ['A2698','A2699','A2700'],
  'AirPods Pro 2 (USB-C)': ['A2931','A3047','A3048'],
  'AirPods Max (Lightning)': ['A2096'],
  'AirPods Max (USB-C)': ['A2825'],
};

// Capacidades comunes (combo único)
window.CATALOGO_CAPACIDADES = [
  '16 GB','32 GB','64 GB','128 GB','256 GB',
  '512 GB','1 TB','2 TB','4 TB','8 TB',
  'N/A (no aplica)',
];

/**
 * Fallas más comunes en taller. El cajero selecciona del combo y, opcional,
 * agrega detalles adicionales. "Otra" abre input libre.
 */
window.FALLAS_COMUNES = [
  'Pantalla rota o estrellada',
  'No carga',
  'No enciende',
  'Batería se agota muy rápido',
  'Se reinicia solo',
  'Se calienta mucho',
  'Sin audio / bocinas no funcionan',
  'Micrófono no funciona',
  'Cámara borrosa o no funciona',
  'Botones no responden (volumen, encendido, home)',
  'Puerto de carga dañado',
  'Wi-Fi o Bluetooth no conecta',
  'Funciona muy lento',
  'Cristal trasero roto',
  'Daño por líquido',
  'Configuración / actualización iOS',
  'Bloqueo iCloud / Find My iPhone',
  'Eliminación de bloqueo MDM',
  'Diagnóstico (cliente no sabe qué tiene)',
  'Otra (especificar abajo)',
];
