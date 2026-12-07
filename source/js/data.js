/* Данные каталога для клиентской логики (ПР 2). В ПР 3 заменяются запросами к серверу. */
"use strict";

const CATEGORIES = {
  cpu: "Процессор",
  motherboard: "Материнская плата",
  ram: "Оперативная память",
  gpu: "Видеокарта",
  ssd: "Накопитель",
  psu: "Блок питания",
  case: "Корпус",
  cooler: "Кулер",
};

const CATEGORY_ORDER = ["cpu", "motherboard", "ram", "gpu", "ssd", "psu", "case", "cooler"];

const COMPONENTS = [
  { id: 1, name: "AMD Ryzen 5 7600", category: "cpu", brand: "AMD", price: 17500, image: "img/cpu.svg", short: "6 ядер / 12 потоков, до 5.1 ГГц, сокет AM5" },
  { id: 2, name: "AMD Ryzen 7 7800X3D", category: "cpu", brand: "AMD", price: 38900, image: "img/cpu.svg", short: "8 ядер, 3D V-Cache 96 МБ — топ для игр" },
  { id: 3, name: "Intel Core i5-13400F", category: "cpu", brand: "Intel", price: 15600, image: "img/cpu.svg", short: "10 ядер (6P+4E), LGA1700, без встроенной графики" },
  { id: 4, name: "MSI PRO B650M-A WiFi", category: "motherboard", brand: "MSI", price: 12400, image: "img/motherboard.svg", short: "Socket AM5, DDR5, Wi-Fi 6E, mATX" },
  { id: 5, name: "ASUS TUF Gaming B760-PLUS", category: "motherboard", brand: "ASUS", price: 14300, image: "img/motherboard.svg", short: "LGA1700, DDR5, 2.5 Гбит Ethernet, ATX" },
  { id: 6, name: "Kingston Fury Beast DDR5 32 ГБ", category: "ram", brand: "Kingston", price: 9400, image: "img/ram.svg", short: "2×16 ГБ, 6000 МТ/с, CL36, EXPO/XMP" },
  { id: 7, name: "ADATA XPG Spectrix D35 16 ГБ", category: "ram", brand: "ADATA", price: 3900, image: "img/ram.svg", short: "2×8 ГБ, DDR4-3600, низкопрофильные модули" },
  { id: 8, name: "Palit GeForce RTX 4060 Dual", category: "gpu", brand: "NVIDIA", price: 30900, image: "img/gpu.svg", short: "8 ГБ GDDR6, DLSS 3, идеальна для 1080p" },
  { id: 9, name: "Gigabyte RTX 4070 Super Gaming OC", category: "gpu", brand: "NVIDIA", price: 51900, image: "img/gpu.svg", short: "12 ГБ GDDR6X, запас для 1440p и 4K" },
  { id: 10, name: "Sapphire Pulse RX 7800 XT", category: "gpu", brand: "AMD", price: 43500, image: "img/gpu.svg", short: "16 ГБ GDDR6, отличная цена за кадр" },
  { id: 11, name: "Samsung 980 Pro 1 ТБ", category: "ssd", brand: "Samsung", price: 8900, image: "img/ssd.svg", short: "PCIe 4.0 NVMe, до 7000 МБ/с чтения" },
  { id: 12, name: "WD Black SN770 2 ТБ", category: "ssd", brand: "Western Digital", price: 12900, image: "img/ssd.svg", short: "PCIe 4.0 NVMe, до 5150 МБ/с, игровая серия" },
  { id: 13, name: "be quiet! Pure Power 12M 750W", category: "psu", brand: "be quiet!", price: 7800, image: "img/psu.svg", short: "80+ Gold, ATX 3.0, нативный 12VHPWR" },
  { id: 14, name: "DeepCool PK650D 650W", category: "psu", brand: "DeepCool", price: 4600, image: "img/psu.svg", short: "80+ Bronze, 650 Вт — для средних сборок" },
  { id: 15, name: "DeepCool CC360 ARGB", category: "case", brand: "DeepCool", price: 5400, image: "img/case.svg", short: "mATX, 3 ARGB-вентилятора, сетчатая панель" },
  { id: 16, name: "DeepCool AK400", category: "cooler", brand: "DeepCool", price: 2900, image: "img/cooler.svg", short: "Башенный кулер, TDP 220 Вт, тихий 120 мм" },
  { id: 17, name: "ID-Cooling SE-214-XT ARGB", category: "cooler", brand: "ID-Cooling", price: 2100, image: "img/cooler.svg", short: "Бюджетный башенный кулер с ARGB-подсветкой" },
];
