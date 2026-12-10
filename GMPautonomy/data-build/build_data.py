"""Build inventory.json for the Autonomous CMC instruments page.

Ladder codes
  iface : N none found, V vendor software only, R read-only data out,
          I industrial control protocol (OPC UA/DA, Modbus, DCS/MTP),
          S vendor SDK or remote API, O open driver / public API
  twin  : N none, G generic unit-op model (not tied to device),
          D vendor or device-linked model, S simulator that takes the same commands
  hw    : N none found, C vendor claim only, A command accepted by third-party control
          (published integration), L closed loop with outcome measured (published)
  gmp   : R research grade, P Part 11-capable software, G established in GMP use
  sclass: m micro (<=0.3 L), b bench (<=40 L), p pilot (<=500 L), P production, a analytical/n.a.
"""
import json, re, sys

SRC = {
 "biobrain": ("Sartorius: Biobrain Supervise (BioPAT MFCS), OPC UA app notes", "https://www.sartorius.com/en/products/process-analytical-technology/process-control-automation/biopat-mfcs"),
 "mfcs_shop": ("Sartorius: BioPAT MFCS device list, Part 11, feed-control recipes", "https://shop.sartorius.com.cn/us/p/biopatmfcs/BioPAT_MFCS"),
 "strg3": ("Sartorius: Biostat STR Gen 3, 50 to 2000 L, Biobrain, ATF", "https://www.sartorius.com/en/products/fermentation-bioreactors/single-use-bioreactors/biostat-str/process-development"),
 "ambr_an": ("Sartorius: analyzers integrated with Ambr 15 and 250", "https://www.sartorius.com/products/fermentation-bioreactors/ambr-multi-parallel-bioreactors/ambr-analyzer"),
 "ambr250": ("Sartorius: Ambr 250 HT Gen 2", "https://www.sartorius.com/products/fermentation-bioreactors/ambr-multi-parallel-bioreactors/ambr-250-high-throughput"),
 "unicorn": ("Cytiva: UNICORN control software, OPC-UA", "https://www.pharmaceuticalonline.com/doc/unicorn-control-chromatography-system-0001"),
 "aktaprocess": ("Cytiva: ÄKTA process, UNICORN or DCS", "https://www.cytivalifesciences.com/en/us/products/items/akta-process-chromatography-system-p-25741"),
 "zenon_mtp": ("COPA-DATA: ÄKTA ready 450 integrated through MTP", "https://issuu.com/copa-data/docs/iu_41_en/47"),
 "bioflo320": ("Eppendorf: BioFlo 320, DeltaV link, 50 to 2000 L with BioFlo 720", "https://eppendorf.com/dk-en/industries-solutions/bioprocessing/bioflo-320-bioprocess-control-system/"),
 "biocommand": ("Eppendorf: BioCommand SCADA, Modbus and OPC", "https://www.eppendorf.com/product-media/doc/en/52574/NB-Software_Brochure_BioCommand-Software_Seamless.pdf"),
 "bioflo320gmp": ("Eppendorf: BioFlo 320 for manufacturing, Part 11", "https://www.eppendorf.com/se-en/Products/Bioprocess/Bioprocess-Equipment-for-Commercial-Manufacturing/BioFlo320-for-commercial-manufacturing-p-PF-900792"),
 "vicell": ("Beckman Coulter: Vi-CELL BLU automation, OPC UA", "https://www.beckman.com/cell-counters-and-analyzers/vi-cell-blu/automation"),
 "vicell_ambr": ("Vi-CELL BLU integrated into Ambr 250 HT", "https://www.selectscience.net/resource/integration-of-the-vi-cell-blu-cell-viability-analyzer-into-the-sartorius-ambr-250-high-throughput"),
 "flex2ols": ("Nova: FLEX2 On-Line Autosampler, OPC, feedback control", "https://www.labcompare.com/5210-Autosamplers/23543929-BioProfile-FLEX2-On-Line-Autosampler/"),
 "flex2_gne": ("Genentech (AIChE 2008): FLEX autosampler to DeltaV via OPC", "https://proceedings.aiche.org/conferences/aiche-annual-meeting/2008/proceeding/paper/480e-automated-monitoring-mammalian-cell-cultures-auto-sampler-and-integrated-multi-functional-line"),
 "cadet": ("CADET open-source bioprocess modeling platform", "https://github.com/cadet"),
 "gosilico": ("Cytiva: GoSilico chromatography digital twins, linked to ÄKTA", "https://www.bioprocessonline.com/doc/gosilico-chromatography-modeling-software-0001"),
 "pioreactor": ("Pioreactor Python package", "https://pypi.org/project/pioreactor"),
 "stratyx": ("Culture Biosciences: Stratyx 250 launch, remote control", "https://www.newswire.ca/news-releases/culture-biosciences-unveils-stratyx-tm-250-the-first-cloud-integrated-mobile-bioreactor-for-cell-culture-process-development-892507855.html"),
 "trubio": ("Thermo Fisher: TruBio and TruChrom on Emerson DeltaV", "https://www.thermofisher.com/ar/en/home/bioprocessing/products/single-use/automation-data-management/software.html"),
 "g3lab": ("Thermo Fisher: HyPerforma G3Lab data sheet", "https://assets.thermofisher.com/TFS-Assets/BPD/Datasheets/hyperforma-g3lab-controller-data-sheet.pdf"),
 "kfcomm_opc": ("Repligen: KF Comm 2 OPC UA server (monitoring)", "https://www.repligen.com/Products/krosflo_tff/krcommk2_software/resources/support%20documents/KB26001-KFComm-OPCUA-Port-Setup.pdf"),
 "kfcomm": ("Repligen: KF Comm 2, Part 11 option", "https://www.repligen.com/technologies/tff/kfcomm2-software"),
 "ktf": ("Repligen: KrosFlo KTF data sheet, OPC DA/UA, EtherNet/IP", "https://cn.repligen.com/_default_upload_bucket/KrosFlo%C2%AE%20KTF%20Systems.pdf"),
 "kmpi": ("Repligen: KrosFlo KMPi, KF Comm 2 bi-directional control", "https://repligen.com/technologies/krosflo-tff-1/systems/kmpi"),
 "figurate": ("Cytiva: Figurate automation for DeltaV DCS", "https://cdn.cytivalifesciences.com/api/public/content/digi-47895-pdf"),
 "xplat": ("Cytiva: X-platform on Figurate / PlantPAx, Bioreactor Scaler", "https://www.bioprocessonline.com/doc/xcellerex-x-platform-bioreactors-0001"),
 "raman": ("Endress+Hauser: Raman Rxn2, OPC / Modbus / HTTPS", "https://dk.endress.com/en/field-instruments-overview/optical-analysis-product-overview/raman-rxn2-analyzer"),
 "catalyx": ("Endress+Hauser and Catalyx: Raman in bioreactor control", "https://bdih-download.endress.com/file/005056A5E3831EEFAAA30627CCAD3975/CS01942L24EN012400%20-Catalyx-Bioreactor-Control.pdf"),
 "lucullus": ("Securecell: Lucullus supported devices", "https://www.securecell.ch/lucullus-supported-devices-integrations"),
 "lucullus_rest": ("Securecell: Lucullus 3.11 REST API and new drivers", "https://www.securecell.ch/insights/release-notes-lucullus-version-3.11"),
 "mtp": ("BioPhorum MTP plugfest", "https://www.automation.com/article/biophorum-mtp-testing-plugfest"),
 "bayer_mtp": ("ABB: MTP modular automation at Bayer", "https://new.abb.com/life-sciences/references/modular-automation-solution-for-life-science-company-bayer-ag"),
 "applikon_my": ("Getinge: Applikon my-Control, OPC server", "https://getinge.com/us/products/applikon-my-control"),
 "applikon_ez2": ("Getinge: Applikon ez2-Control, OPC, Part 11", "https://www.getinge.com/us/products/applikon-ez2-control"),
 "vcontrol": ("Getinge: V-Control, DeltaV to Applikon via OPC", "https://getinge.com/us/products/applikon-v-control"),
 "chibio": ("Steel et al. 2020, Chi.Bio, PLOS Biology", "https://pmc.ncbi.nlm.nih.gov/articles/PMC7419009"),
 "evolver": ("Wong et al. 2018, eVOLVER, Nature Biotechnology", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6035058"),
 "rotea": ("Thermo Fisher: CTS Rotea OPC-UA connectivity guide", "https://documents.thermofisher.com/TFS-Assets/LSG/manuals/MAN1000686-CTS-CompleoOPCUAConnectivityGuide-UG.pdf"),
 "vios": ("Thermo Fisher: OPC UA gateway for CO2 incubators", "https://assets.thermofisher.com/TFS-Assets/LPD/Flyers/CO2-VIOS-OPCUA.pdf"),
 "hamilton": ("Hamilton: liquid-handler API", "https://hamiltoncompany.com/hamilton-api"),
 "yokogawa_br": ("Yokogawa: BR1000 controlled by Lucullus", "https://yokogawa.com/library/resources/application-notes/leveraging-software-innovations-for-automation-and-control-of-mammalian-cell-culture-bioprocesses"),
}

# default footprint (w, d, h) in mm by archetype
DIMS = {
 "sub_tank": (1800,1300,2400), "stainless_tank": (2200,2000,3600), "rocker": (900,700,600),
 "fixed_bed": (900,700,1500), "bench_bioreactor": (650,500,800), "parallel_bench": (950,600,700),
 "microscale_workcell": (2000,950,2100), "microscale_bench": (700,600,500), "open_device": (160,160,260),
 "shaker": (1000,800,900), "shaker_large": (2000,1100,1900), "atf": (700,600,1500),
 "probe_analyzer": (500,450,450), "sensor": (250,200,350), "analyzer_benchtop": (600,600,600),
 "autosampler": (550,500,550), "centrifuge_disc": (1700,1300,1900), "su_centrifuge": (1300,950,1700),
 "centrifuge_floor": (800,900,1000), "filter_holder": (800,700,1400), "filter_skid": (1600,950,1700),
 "acoustic": (1000,800,1600), "tff_bench": (700,550,650), "tff_skid": (1800,1000,1900),
 "chrom_bench": (650,620,720), "chrom_pilot": (1300,900,1650), "chrom_process": (2300,1150,2050),
 "column": (900,900,2300), "mixer": (1700,1500,2100), "buffer_skid": (2200,1100,2000), "pump": (350,300,300),
 "integrity_tester": (450,400,350), "freezer_ult": (900,900,2000), "ln2_tank": (1300,1300,1250),
 "crf": (650,550,500), "thaw": (300,300,300), "automated_store": (2600,1600,2200), "bulk_fill_robot": (1600,1300,2200),
 "freezer_plate": (1400,1000,1600), "bsc": (1900,800,2200), "co2_incubator": (650,750,900),
 "hplc_stack": (1000,600,900), "lcms": (1700,800,1300), "ce_bench": (800,700,600), "plate_reader": (450,520,350),
 "liquid_handler": (1700,900,1000), "small": (300,320,280), "utility_skid": (2600,1500,3000),
 "autoclave": (1500,1700,2200), "env_monitor": (350,250,400), "server_rack": (600,1000,2000),
}

rows = []
def r(op, mfr, model, typ, arch, scale, sclass, iface, proto, twin, hw, gmp, src="", note="", spans=False, dims=None):
    rows.append(dict(op=op, mfr=mfr, model=model, typ=typ, arch=arch, scale=scale, sclass=sclass,
                     iface=iface, proto=proto, twin=twin, hw=hw, gmp=gmp, src=src.split(), note=note,
                     spans=spans, dims=dims))

# ---------------- Cell bank & thaw ----------------
o="cell_bank"
r(o,"Thermo Fisher","CryoMed 7452 controlled-rate freezer","Controlled-rate freezer","crf","1.7 L chamber","b","V","Vendor software","N","N","P")
r(o,"Planer","Kryo 560-16","Controlled-rate freezer","crf","16 L chamber","b","V","Vendor software","N","N","P")
r(o,"Cytiva","VIA Freeze Quad","Cryogen-free controlled-rate freezer","crf","4 bags","b","V","Vendor software","N","N","P")
r(o,"Cytiva","VIA Thaw CB1000","Dry thawing device","thaw","1 bag","b","N","None","N","N","R")
r(o,"BioLife Solutions","ThawSTAR CFT2","Automated vial thawer","thaw","1 vial","m","N","None","N","N","R")
r(o,"Chart MVE","HEco 1800 series LN2 freezer","Liquid-nitrogen storage","ln2_tank","about 50 000 vials","a","R","Controller data out","N","N","G")
r(o,"Azenta Life Sciences","BioStore III Cryo","Automated cryogenic store","automated_store","sample store","a","V","Vendor software","N","N","G")
r(o,"Thermo Fisher","TSX Universal ULT freezer","−80 °C freezer","freezer_ult","about 800 L","a","R","Alarm and data out","N","N","G")
r(o,"Eppendorf","CryoCube F740hi","−80 °C freezer","freezer_ult","740 L","a","R","VisioNize data out","N","N","G")
r(o,"Thermo Fisher","Herasafe 2030i","Class II biosafety cabinet","bsc","n.a.","a","N","None","N","N","G")
r(o,"Thermo Fisher","Heracell VIOS 160i","CO2 incubator","co2_incubator","165 L","b","R","OPC UA gateway","N","C","G","vios","OPC UA gateway accessory for integration with plant systems.")
r(o,"Thermo Fisher","Forma Steri-Cycle i160","CO2 incubator","co2_incubator","165 L","b","R","OPC UA gateway","N","C","G","vios")
r(o,"Eppendorf","CellXpert C170i","CO2 incubator","co2_incubator","170 L","b","R","VisioNize data out","N","N","R")
r(o,"Thermo Fisher","CTS Rotea counterflow centrifuge","Cell wash and concentration","su_centrifuge","up to 20 L input","b","I","OPC UA command nodes","N","C","G","rotea","OPC-UA guide lists command nodes, not only read tags.",dims=(500,450,500))

# ---------------- Media & buffer prep ----------------
o="media_buffer"
r(o,"Thermo Fisher","HyPerforma DS 300 single-use mixer","Single-use mixer","mixer","50 to 300 L","p","I","DeltaV / TruBio option","G","C","G")
r(o,"Merck","Mobius Power MIX 2000","Single-use mixer","mixer","2000 L","P","V","Vendor controller","G","N","G")
r(o,"Cytiva","Xcellerex XDM mixer","Single-use mixer","mixer","up to 2000 L","P","I","Figurate DCS option","G","C","G")
r(o,"Asahi Kasei Bioprocess","MOTIF inline buffer formulation","In-line buffer formulation","buffer_skid","up to about 4000 L/h","P","I","PLC, OPC","G","C","G")
r(o,"Merck","Milli-Q IQ 7000","Lab water purification","small","up to 15 L/h","a","R","Data out","N","N","P",dims=(400,450,650))
r(o,"Sartorius","Combics 2 floor scale","Process scale","small","up to 600 kg","a","R","Serial data out","N","N","G",dims=(1000,1000,900))
r(o,"Levitronix","PuraLev 200SU","Magnetically levitated pump","pump","up to 75 L/min","p","I","Modbus, analog","N","C","G")
r(o,"Watson-Marlow","530 / 630 process pump","Peristaltic pump","pump","up to 18 L/min","p","I","PROFINET, EtherNet/IP options","N","C","G")
r(o,"PendoTECH","PressureMAT monitor","Single-use sensor monitor","sensor","n.a.","a","R","Analog and data out","N","N","G")
r(o,"Sartorius","Flexact buffer and media system","Automated media/buffer prep","buffer_skid","up to 1000 L","p","I","Biobrain option","G","C","G")

# ---------------- Seed train ----------------
o="seed_train"
r(o,"Kuhner","ISF1-X","Shaker incubator","shaker","flasks to 5 L","b","V","Vendor software","G","N","R")
r(o,"Kuhner","SB200-X","Orbitally shaken bioreactor","shaker_large","up to 200 L bags","p","V","Vendor software","G","N","P")
r(o,"Infors HT","Multitron","Shaker incubator","shaker","flasks to 5 L","b","V","eve software","G","N","R")
r(o,"Thermo Fisher","MaxQ 8000","Shaker incubator","shaker","flasks to 6 L","b","V","Front panel","G","N","R")
r(o,"Eppendorf","Innova S44i","Shaker incubator","shaker","flasks to 5 L","b","R","VisioNize data out","G","N","R")
r(o,"Cytiva","ReadyToProcess WAVE 25","Rocking bioreactor","rocker","up to 25 L","b","I","UNICORN, OPC-DA","G","A","G","lucullus unicorn","Lucullus lists WAVE with monitoring and control over OPC-DA.")
r(o,"Sartorius","Biostat RM 50","Rocking bioreactor","rocker","up to 25 L","b","I","Biobrain / MFCS","G","A","G","mfcs_shop")
r(o,"Thermo Fisher","HyPerforma Rocker Bioreactor","Rocking bioreactor","rocker","up to 25 L","b","I","TruBio / DeltaV","G","C","G")
r(o,"Cytiva","Xuri Cell Expansion System W25","Rocking bioreactor (cell therapy)","rocker","up to 25 L","b","I","UNICORN","G","C","G")
r(o,"PBS Biotech","PBS-80 MAG Vertical-Wheel","Vertical-wheel bioreactor","sub_tank","80 L","p","V","Vendor software","G","N","P",dims=(1300,1000,1700))
r(o,"Corning","Ascent Fixed Bed Bioreactor","Fixed-bed bioreactor","fixed_bed","up to 1000 m² surface","p","V","Vendor controller","G","N","G")
r(o,"Univercells Technologies","scale-X carbo","Fixed-bed bioreactor","fixed_bed","up to 600 m² surface","p","V","Vendor controller","G","N","G")
r(o,"Getinge Applikon","AppliFlex ST with my-Control","Single-use bench bioreactor","bench_bioreactor","up to 10 L","b","I","OPC server","G","A","P","applikon_my vcontrol")
r(o,"Repligen","XCell ATF 2 with lab controller","ATF perfusion device","atf","up to 10 L reactor","b","V","Vendor controller","G","N","R",dims=(450,400,700))
r(o,"Merck","Mobius CellReady 3 L","Single-use bench bioreactor","bench_bioreactor","3 L","b","V","Vendor controller","G","N","R")
r(o,"Distek","BIOne 1250","Bench bioreactor controller","bench_bioreactor","up to 15 L","b","I","OPC UA, OPC-DA","G","A","P","lucullus")

# ---------------- Scale-down PD ----------------
o="microscale_pd"
r(o,"Sartorius","Ambr 15 Cell Culture","Automated micro-bioreactor","microscale_workcell","24 or 48 × 15 mL","m","I","OPC, Lucullus driver","G","A","P","lucullus ambr_an","Industry scale-down model for clone and media screening.")
r(o,"Sartorius","Ambr 15 Fermentation","Automated micro-bioreactor","microscale_workcell","24 or 48 × 15 mL","m","I","OPC, Lucullus driver","G","A","P","lucullus")
r(o,"Sartorius","Ambr 250 High Throughput Gen 2","Automated mini-bioreactor","microscale_workcell","12 or 24 × 250 mL","m","I","OPC UA to Biobrain","G","A","P","biobrain ambr250 vicell_ambr","Scale-down model; Vi-CELL BLU integrated for online counts.")
r(o,"Sartorius","Ambr 250 Modular","Parallel mini-bioreactor","parallel_bench","2 to 8 × 250 mL","m","I","OPC, Lucullus driver","G","A","P","lucullus")
r(o,"Beckman Coulter","BioLector XT","Micro-bioreactor","microscale_bench","48 × 1 mL","m","V","Vendor software","G","N","R")
r(o,"Beckman Coulter","RoboLector","Micro-bioreactor with liquid handler","microscale_workcell","48 × 1 mL","m","V","Vendor software","G","N","R")
r(o,"Eppendorf","DASbox Mini Bioreactor System","Parallel mini-bioreactor","parallel_bench","4 to 24 × 250 mL","m","I","OPC UA, OPC-DA","G","A","P","lucullus")
r(o,"Eppendorf","DASGIP Parallel Bioreactor System","Parallel bench bioreactor","parallel_bench","4 to 16 × up to 3.8 L","b","I","OPC UA, OPC-DA","G","A","P","lucullus")
r(o,"Eppendorf","BioFlo 120","Bench bioreactor controller","bench_bioreactor","up to 40 L","b","I","Modbus, serial","G","A","R","biocommand lucullus")
r(o,"Eppendorf","BioFlo 320","Bench bioreactor controller","bench_bioreactor","250 mL to 40 L","b","I","Modbus, OPC UA modules, DeltaV","G","A","P","bioflo320 biocommand bioflo320gmp","Same control family as BioFlo 720 (50 to 2000 L).",spans=True)
r(o,"Eppendorf","SciVario twin","Bench bioreactor controller","bench_bioreactor","up to 40 L","b","I","OPC","G","A","R","lucullus")
r(o,"Getinge Applikon","my-Control","Bench bioreactor controller","bench_bioreactor","up to 20 L","b","I","OPC server, DeltaV via V-Control","G","A","P","applikon_my vcontrol")
r(o,"Getinge Applikon","ez2-Control","Bench bioreactor controller","bench_bioreactor","up to 20 L","b","I","OPC server, DeltaV","G","A","P","applikon_ez2 vcontrol","Vendor states 21 CFR Part 11 compatible.")
r(o,"Getinge Applikon","in-Control","Bench bioreactor controller","bench_bioreactor","up to 20 L","b","I","OPC, Lucullus driver","G","A","P","lucullus")
r(o,"Getinge Applikon","micro-Matrix","Micro-bioreactor","microscale_bench","24 × 5 mL","m","V","Vendor software","G","N","R")
r(o,"Infors HT","Multifors 2","Parallel bench bioreactor","parallel_bench","6 × up to 1 L","b","I","OPC, Lucullus driver","G","A","R","lucullus")
r(o,"Infors HT","Labfors 5","Bench bioreactor","bench_bioreactor","up to 13 L","b","I","OPC, Lucullus driver","G","A","R","lucullus")
r(o,"Infors HT","Minifors 2","Bench bioreactor","bench_bioreactor","up to 6 L","b","V","eve software","G","N","R")
r(o,"H.E.L Group","BioXplorer 400","Parallel bench bioreactor","parallel_bench","8 × 400 mL","m","I","Modbus TCP, OPC-DA","G","A","R","lucullus")
r(o,"BBI-biotech","xCubio","Parallel bench bioreactor","parallel_bench","up to 12 vessels","b","I","OPC UA, OPC-DA","G","A","R","lucullus")
r(o,"Sartorius","Biostat B","Bench bioreactor","bench_bioreactor","up to 10 L","b","I","Biobrain / MFCS","G","A","P","mfcs_shop")
r(o,"Sartorius","Biostat B-DCU II","Bench bioreactor","bench_bioreactor","up to 10 L","b","I","Biobrain / MFCS","G","L","P","mfcs_shop","MFCS recipe: feed and bleed controlled from cell density.")
r(o,"Thermo Fisher","HyPerforma G3Lab controller","Bench bioreactor controller","bench_bioreactor","up to 50 L","b","I","DeltaV, OPC-DA","G","A","P","g3lab trubio","TruBio on DeltaV, developed to GAMP 5.",spans=True)
r(o,"Yokogawa","BR1000","Bench bioreactor","bench_bioreactor","up to 2 L","b","I","Lucullus driver","G","A","R","yokogawa_br")
r(o,"Culture Biosciences","Stratyx 250","Cloud-connected mini-bioreactor","parallel_bench","250 mL","m","S","Cloud remote control","G","C","R","stratyx","Vendor states real-time remote control from the cloud.")
r(o,"Pioreactor","Pioreactor 20 mL","Open-source mini-bioreactor","open_device","20 mL","m","O","Python app","G","A","R","pioreactor")
r(o,"Open source (Oxford)","Chi.Bio","Open-source continuous culture","open_device","about 20 mL","m","O","Web / Python","G","L","R","chibio","Published turbidostat and optogenetic feedback control.")
r(o,"Open source (Boston University)","eVOLVER","Open-source continuous culture","open_device","16 × 40 mL per unit","m","O","Web / Python","G","L","R","evolver","Published density-feedback routines.",dims=(500,500,450))
r(o,"2mag","bioREACTOR 48","Micro-bioreactor","microscale_bench","48 × 15 mL","m","V","Vendor software","G","N","R")
r(o,"Erbi Biosystems","Breez","Microfluidic perfusion bioreactor","microscale_bench","2 mL","m","V","Vendor software","G","N","R")

# ---------------- Production bioreactor ----------------
o="production_br"
str_dims={50:(1500,1000,1900),200:(1800,1300,2400),500:(2100,1500,2800),1000:(2400,1800,3100),2000:(2800,2200,3500)}
for v,d in str_dims.items():
    r(o,"Sartorius",f"Biostat STR {v} L Gen 3","Single-use stirred-tank bioreactor","sub_tank",f"{v} L","p" if v<=500 else "P","I","OPC UA, Biobrain","D","L" if v==50 else "A","G",
      "strg3 biobrain mfcs_shop" if v==50 else "strg3 biobrain","BioPAT Process Insights for scaling; ATF control integrated." if v!=50 else "Perfusion recipe with cell-density feed control.",spans=True,dims=d)
for v,d in {50:(1500,1100,2000),500:(2300,1700,3000),5000:(3600,3000,4600)}.items():
    r(o,"Thermo Fisher",f"HyPerforma DynaDrive {v} L","Single-use stirred-tank bioreactor","sub_tank",f"{v} L","p" if v<=500 else "P","I","TruBio on DeltaV","G","A","G","trubio",spans=True,dims=d)
for v,d in {250:(1900,1400,2500),2000:(2800,2200,3500)}.items():
    r(o,"Thermo Fisher",f"HyPerforma S.U.B. {v} L","Single-use stirred-tank bioreactor","sub_tank",f"{v} L","p" if v<=500 else "P","I","TruBio on DeltaV","G","A","G","trubio",spans=True,dims=d)
for v,d in {50:(1500,1100,2000),200:(1800,1300,2400),500:(2100,1500,2800),2000:(2800,2200,3500)}.items():
    r(o,"Cytiva",f"Xcellerex XDR-{v}","Single-use stirred-tank bioreactor","sub_tank",f"{v} L","p" if v<=500 else "P","I","Figurate on DeltaV, OPC-DA","G","A","G","figurate lucullus",spans=True,dims=d)
for v,d in {200:(1800,1300,2400),2000:(2800,2200,3500)}.items():
    r(o,"Cytiva",f"Xcellerex X-platform X{v}","Single-use stirred-tank bioreactor","sub_tank",f"{v} L","p" if v<=500 else "P","I","Figurate on PlantPAx","D","A","G","xplat","Cytiva Bioreactor Scaler sets scale-up targets.",spans=True,dims=d)
for v,d in {200:(1800,1300,2400),2000:(2800,2200,3500)}.items():
    r(o,"Merck",f"Mobius {v} L bioreactor","Single-use stirred-tank bioreactor","sub_tank",f"{v} L","p" if v<=500 else "P","I","DCS option","G","C","G",dims=d)
r(o,"Eppendorf","BioFlo 720","Pilot/production controller","sub_tank","50 to 2000 L","P","I","Modbus, DeltaV","G","A","P","bioflo320 biocommand",spans=True,dims=(2400,1800,3000))
r(o,"ABEC","CSR 4000 L","Single-use bioreactor","sub_tank","4000 L","P","I","DCS integration","G","C","G",dims=(3400,2800,4300))
r(o,"ABEC","CSR 6000 L","Single-use bioreactor","sub_tank","6000 L","P","I","DCS integration","G","C","G",dims=(3800,3200,4800))
r(o,"Cytiva","Allegro STR 2000","Single-use stirred-tank bioreactor","sub_tank","2000 L","P","I","DCS integration","G","C","G",dims=(2800,2200,3500))
r(o,"Sartorius","Biostat D-DCU","Stainless pilot bioreactor","stainless_tank","up to 200 L","p","I","Biobrain / MFCS","G","A","G","mfcs_shop",dims=(1600,1400,2600))
r(o,"Sartorius","Stainless production bioreactor","Stainless stirred tank","stainless_tank","2000 to 15 000 L","P","I","Biobrain / MFCS","G","A","G","mfcs_shop",dims=(4200,4200,7000))
r(o,"Bioengineering AG","NLF / LP pilot fermenter","Stainless pilot bioreactor","stainless_tank","up to 300 L","p","I","SQL / ODBC","G","A","G","lucullus",dims=(1700,1500,2800))
r(o,"Infors HT","Techfors","Stainless pilot bioreactor","stainless_tank","up to 300 L","p","I","OPC, Lucullus driver","G","A","P","lucullus",dims=(1700,1400,2700))

# ---------------- Upstream PAT ----------------
o="pat_upstream"
r(o,"Endress+Hauser","Raman Rxn2","Raman analyzer","probe_analyzer","in-line, 4 channels","a","I","OPC, Modbus, HTTPS","G","L","G","raman catalyx","Used in closed-loop bioreactor control with Catalyx OpenBio.")
r(o,"Endress+Hauser","Raman Rxn4","Raman analyzer","probe_analyzer","in-line, 4 channels","a","I","OPC, Modbus","G","C","G")
r(o,"Sartorius","Ambr Analysis Module (BioPAT Spectro)","Raman for Ambr","probe_analyzer","Ambr 15 / 250","a","I","Direct Ambr integration","G","A","P","ambr_an")
r(o,"Sartorius","Ambr Analysis Module (pH)","At-line pH for Ambr","small","60 to 200 µL sample","a","I","Direct Ambr integration","N","A","P","ambr_an")
r(o,"Hamilton","Incyte Arc","Capacitance viable-cell sensor","sensor","in-line","a","I","Modbus (Arc)","G","A","G","lucullus_rest")
r(o,"Hamilton","VisiFerm DO Arc","Optical DO sensor","sensor","in-line","a","I","Modbus (Arc)","N","C","G")
r(o,"Aber Instruments","FUTURA pico","Capacitance biomass sensor","sensor","in-line","a","I","Modbus, analog","G","C","G")
r(o,"Mettler Toledo","InPro 6860i with M800","Optical DO sensor and transmitter","sensor","in-line","a","I","ISM, fieldbus","N","C","G")
r(o,"Sartorius","BioPAT Viamass","Single-use capacitance sensor","sensor","in-line","a","I","Biobrain / MFCS","G","A","P","mfcs_shop")
r(o,"Sartorius","BioPAT Xgas","Off-gas analyzer","sensor","on-line","a","I","Biobrain / MFCS","G","A","P","mfcs_shop")
r(o,"Sartorius","BioPAT Trace","On-line glucose / lactate","analyzer_benchtop","on-line","a","I","Biobrain / MFCS","N","A","P","mfcs_shop")
r(o,"Beckman Coulter","Vi-CELL BLU","Cell viability analyzer","analyzer_benchtop","24 samples / 96-well","a","I","OPC UA, .NET client","N","A","P","vicell vicell_ambr","Automation mode accepts samples from a robot; integrated with Ambr 250.")
r(o,"Roche CustomBiotech","Cedex HiRes","Cell counter","analyzer_benchtop","20 samples","a","R","Ambr data connectivity","N","N","P","ambr_an")
r(o,"Roche CustomBiotech","Cedex Bio HT","Metabolite analyzer","analyzer_benchtop","high throughput","a","R","Data out","N","N","P",dims=(1100,750,700))
r(o,"Nova Biomedical","BioProfile FLEX2","Cell culture analyzer (16 tests)","analyzer_benchtop","275 µL per test","a","I","OPC via OLS","N","L","G","flex2ols ambr_an")
r(o,"Nova Biomedical","FLEX2 On-Line Autosampler","Bioreactor autosampler","autosampler","up to 10 reactors","a","I","OPC to control systems","N","L","G","flex2ols flex2_gne","Automated sampling, analysis and feedback control; DeltaV link shown by Genentech.")
r(o,"Securecell","Numera","Bioprocess autosampler","autosampler","multi-reactor","a","S","Lucullus REST","N","C","P")
r(o,"YSI (Xylem)","2950D","Biochemistry analyzer","analyzer_benchtop","96-well / vials","a","R","Serial data out","N","N","R")
r(o,"BlueSens","BlueInOne Ferm","Off-gas sensor","sensor","on-line","a","I","Modbus, analog","G","C","R")
r(o,"Thermo Fisher","Prima BT","Bench process mass spectrometer","analyzer_benchtop","off-gas, multi-stream","a","I","OPC","G","C","G")
r(o,"Flownamics","Seg-Flow S3","Bioreactor autosampler","autosampler","up to 8 reactors","a","I","Analyzer and controller links","N","C","P")
r(o,"Waters","PATROL UPLC","At-line process UPLC","hplc_stack","titer at line","a","I","Process control link","N","C","G")
r(o,"ChemoMetec","NucleoCounter NC-202","Cell counter","small","single sample","a","V","NucleoView","N","N","P")

# ---------------- Harvest & clarification ----------------
o="harvest"
r(o,"Alfa Laval","Culturefuge 400","Disc-stack centrifuge","centrifuge_disc","up to 2000 L batches","P","I","PLC, OPC","G","C","G")
r(o,"GEA","kytero 10","Single-use centrifuge","su_centrifuge","up to 2000 L batches","P","I","PLC","G","C","G")
r(o,"GEA","CSC 6","Disc-stack centrifuge (pilot)","centrifuge_disc","up to 500 L batches","p","I","PLC","G","C","G",dims=(1200,1000,1600))
r(o,"Sartorius","ksep 6000S","Single-use fluidized-bed centrifuge","su_centrifuge","up to 2000 L batches","P","I","PLC","G","C","G")
r(o,"Pneumatic Scale Angelus","UniFuge Pilot","Single-use centrifuge","su_centrifuge","up to 500 L batches","p","I","PLC","G","C","G")
r(o,"Merck","Millistak+ Pod holder","Depth-filter holder","filter_holder","up to 2000 L","P","N","None (manual)","G","N","G")
r(o,"Merck","Mobius FlexReady clarification","Clarification skid","filter_skid","up to 2000 L","P","I","PLC, DCS option","G","C","G")
r(o,"Solventum (3M)","Zeta Plus Encapsulated holder","Depth-filter holder","filter_holder","up to 2000 L","P","N","None (manual)","G","N","G")
r(o,"Cytiva","Stax depth filtration with Allegro skid","Clarification skid","filter_skid","up to 2000 L","P","V","Vendor controller","G","N","G")
r(o,"Sartorius","Sartoclear Dynamics Lab","Body-feed filtration kit","small","up to 10 L","b","N","None (manual)","G","N","R")
r(o,"Repligen","KrosFlo TFDF Lab","Tangential-flow depth filtration","tff_bench","up to 50 L","b","R","KF Comm 2, OPC UA monitoring","G","C","P","kfcomm_opc")
r(o,"Repligen","XCell ATF 10 with C410 controller","ATF perfusion / harvest","atf","up to 2000 L reactor","P","V","Vendor controller","G","N","G",dims=(900,800,1900))
r(o,"Cytiva","Cadence Acoustic Separator","Acoustic cell separation","acoustic","up to 2000 L","P","V","Vendor controller","G","N","P")
r(o,"Thermo Fisher","Sorvall BIOS 16","Bioprocessing bottle centrifuge","centrifuge_floor","6 × 2.3 L","b","V","Front panel","N","N","R")
r(o,"Beckman Coulter","Avanti JXN-26","High-speed floor centrifuge","centrifuge_floor","6 × 1 L","b","V","Front panel","N","N","R")

# ---------------- Capture chromatography ----------------
o="capture"
r(o,"Cytiva","ÄKTA avant 150","Lab chromatography system","chrom_bench","up to 150 mL/min","b","I","UNICORN, OPC-UA","D","C","P","unicorn gosilico")
r(o,"Cytiva","ÄKTA pure 25","Lab chromatography system","chrom_bench","up to 25 mL/min","b","I","UNICORN, OPC-UA","D","C","P","unicorn gosilico")
r(o,"Cytiva","ÄKTA pcc 75","Periodic counter-current system","chrom_bench","up to 75 mL/min","b","I","UNICORN, OPC-UA","D","C","P","unicorn gosilico")
r(o,"Cytiva","ÄKTA process","Process chromatography system","chrom_process","1 to 2000 L/h","P","I","UNICORN or customer DCS","D","A","G","aktaprocess unicorn gosilico","UNICORN spans bench to production.",spans=True)
r(o,"Cytiva","AxiChrom 450 column","Process column","column","450 mm i.d.","P","N","None (passive)","G","N","G","cadet")
r(o,"Sartorius","Resolute BioSMB PD","Multi-column chromatography","chrom_bench","bench continuous","b","I","Vendor software, OPC","G","C","P")
r(o,"Sartorius","Resolute BioSMB Process 80","Multi-column chromatography","chrom_process","production continuous","P","I","PLC, OPC","G","C","G")
r(o,"YMC","Contichrom CUBE","Twin-column chromatography","chrom_bench","bench continuous","b","V","Vendor software","G","N","P")
r(o,"Tecan","Fluent with RoboColumns","High-throughput resin screening","liquid_handler","200 to 600 µL columns","m","S","FluentControl API","G","C","R")
r(o,"Cytiva","ÄKTA pilot 600","Pilot chromatography system","chrom_pilot","up to 600 mL/min","p","I","UNICORN, OPC-UA","D","C","G","unicorn gosilico")

# ---------------- Viral inactivation & hold ----------------
o="viral_inact"
r(o,"Sartorius","Flexsafe Pro Mixer","Single-use mixer (low-pH hold)","mixer","50 to 1000 L","p","I","PLC, Biobrain option","G","C","G")
r(o,"Hamilton","EasyFerm Plus pH Arc","pH sensor","sensor","in-line","a","I","Modbus (Arc)","N","A","G","lucullus_rest")
r(o,"Mettler Toledo","InPro 3253i pH with ISM","pH sensor","sensor","in-line","a","I","ISM, fieldbus","N","C","G")
r(o,"PendoTECH","Single-use pH sensor and monitor","Single-use pH","sensor","in-line","a","R","Analog and data out","N","N","G")

# ---------------- Polishing ----------------
o="polishing"
r(o,"Cytiva","ÄKTA ready 450","Single-use chromatography system","chrom_pilot","up to 450 L/h","p","I","UNICORN, MTP","D","A","G","zenon_mtp unicorn gosilico","Integrated into a zenon orchestration layer through an MTP file.")
r(o,"Thermo Fisher","DynaChrom","Single-use chromatography system","chrom_pilot","pilot to production","p","I","TruChrom on DeltaV","G","A","G","trubio")
r(o,"Merck","Mobius FlexReady chromatography","Single-use chromatography system","chrom_pilot","pilot to production","p","I","PLC, DCS option","G","C","G")
r(o,"Sartorius","Resolute Flowdrive","Process chromatography system","chrom_pilot","pilot to production","p","I","PLC, OPC","G","C","G")
r(o,"Sartorius","BioSC Pilot","Multi-step continuous DSP","chrom_pilot","pilot continuous","p","I","Vendor software, OPC","G","C","P")
r(o,"Bio-Rad","NGC Discover 100 Pro","Lab chromatography system","chrom_bench","up to 100 mL/min","b","V","ChromLab","G","N","P")
r(o,"Bio-Rad","NGC Quest 10 Plus","Lab chromatography system","chrom_bench","up to 10 mL/min","b","V","ChromLab","G","N","R")
r(o,"Knauer","AZURA Bio purification system","Lab chromatography system","chrom_bench","up to 50 mL/min","b","V","PurityChrom","G","N","R")
r(o,"Cytiva","Allegro MVP single-use system","Single-use process skid","chrom_pilot","pilot to production","p","V","Vendor controller","G","N","G")

# ---------------- Viral filtration ----------------
o="viral_filtration"
r(o,"Asahi Kasei Bioprocess","Planova filter housing","Virus-filter holder","filter_holder","up to 4 m²","P","N","None (manual)","G","N","G")
r(o,"Merck","Mobius FlexReady virus filtration","Virus filtration skid","filter_skid","pilot to production","P","I","PLC, DCS option","G","C","G")
r(o,"Sartorius","Sartocheck 5 plus","Filter integrity tester","integrity_tester","n.a.","a","R","Data out, Part 11","N","N","G")
r(o,"Merck","Integritest 5","Filter integrity tester","integrity_tester","n.a.","a","R","Data out, Part 11","N","N","G")
r(o,"Cytiva","Palltronic Flowstar V","Filter integrity tester","integrity_tester","n.a.","a","R","Data out, Part 11","N","N","G")
r(o,"Asahi Kasei Bioprocess","Planova leak tester","Virus-filter leak tester","integrity_tester","n.a.","a","N","Front panel","N","N","G")

# ---------------- UF/DF & formulation ----------------
o="ufdf"
r(o,"Repligen","KrosFlo KR2i","Lab TFF system","tff_bench","2 mL to 15 L","b","R","KF Comm 2, OPC UA monitoring","G","C","P","kfcomm_opc kfcomm")
r(o,"Repligen","KrosFlo KMPi","Lab TFF system","tff_bench","up to 50 L","b","R","KF Comm 2, OPC UA monitoring","G","C","P","kfcomm_opc kmpi kfcomm")
r(o,"Repligen","KrosFlo KTF","Process TFF system","tff_skid","5 to 2000 L","P","I","OPC DA / UA, EtherNet/IP","G","C","G","ktf","Remote control via EtherNet/IP; 21 CFR 11 enabled.")
r(o,"Repligen","KrosFlo KPS","Process TFF system","tff_skid","pilot to production","P","I","OPC, EtherNet/IP","G","C","G")
r(o,"Cytiva","ÄKTA flux s","Lab TFF system","tff_bench","up to 10 L","b","V","Front panel","G","N","R")
r(o,"Cytiva","ÄKTA readyflux","Single-use TFF system","tff_skid","pilot to production","p","I","UNICORN, OPC-UA","G","C","G","unicorn")
r(o,"Sartorius","Sartoflow Smart","Lab TFF system","tff_bench","up to 20 L","b","V","Vendor software","G","N","P")
r(o,"Sartorius","Sartoflow Advanced","Process TFF system","tff_skid","pilot to production","P","I","PLC, Biobrain option","G","C","G")
r(o,"Merck","Mobius FlexReady TFF","Single-use TFF skid","tff_skid","pilot to production","p","I","PLC, DCS option","G","C","G")
r(o,"Cytiva","Cadence inline concentrator holder","Single-pass TFF","filter_holder","in-line","p","N","None (manual)","G","N","G")

# ---------------- Bulk DS fill & freeze ----------------
o="ds_fill"
r(o,"Single Use Support","RoSS.FILL","Automated bulk fill","bulk_fill_robot","bags 5 mL to 50 L","P","I","PLC, MES link","N","C","G")
r(o,"Single Use Support","RoSS.pFTU","Plate freeze-thaw unit","freezer_plate","bags up to 50 L","P","I","PLC","N","C","G")
r(o,"Sartorius","Celsius FFT","Controlled freeze-thaw","freezer_plate","bags up to 16.6 L","p","V","Vendor controller","N","N","G")
r(o,"Stirling Ultracold","SU780XLE","−80 °C freezer","freezer_ult","780 L","a","R","Data out","N","N","G")
r(o,"Thermo Fisher","CryoMed 7454 large-format freezer","Controlled-rate freezer","crf","bulk bags","p","V","Vendor software","N","N","P",dims=(900,700,900))

# ---------------- QC & release analytics ----------------
o="qc_analytics"
q=[
("Waters","ACQUITY Premier UPLC","UHPLC","hplc_stack","S","Empower Toolkit","G"),
("Waters","BioAccord LC-MS","Compact LC-MS","lcms","R","waters_connect, Ambr link","G"),
("Agilent","1290 Infinity II Bio LC","UHPLC","hplc_stack","S","OpenLab CDS API","G"),
("Agilent","6545XT AdvanceBio LC/Q-TOF","LC-MS","lcms","S","MassHunter API","G"),
("Thermo Fisher","Vanquish Flex UHPLC","UHPLC","hplc_stack","S","Chromeleon SDK","G"),
("Thermo Fisher","Orbitrap Exploris 240","LC-MS","lcms","S","Instrument API","G"),
("Shimadzu","Nexera Bio","UHPLC","hplc_stack","V","LabSolutions","G"),
("SCIEX","BioPhase 8800","Multi-capillary CE","ce_bench","V","BioPhase software","G"),
("SCIEX","PA 800 Plus","Capillary electrophoresis","ce_bench","V","32 Karat","G"),
("Bio-Techne","Maurice","cIEF and CE-SDS","ce_bench","V","Compass","G"),
("Bio-Techne","Jess","Simple Western","ce_bench","V","Compass","R"),
("Bio-Techne","Ella","Microfluidic immunoassay","analyzer_benchtop","V","SimplePlex Runner","G"),
("Waters (Wyatt)","DynaPro Plate Reader III","Plate DLS","plate_reader","V","DYNAMICS","P"),
("Waters (Wyatt)","DAWN MALS","SEC-MALS detector","analyzer_benchtop","V","ASTRA","P"),
("Malvern Panalytical","Zetasizer Ultra","DLS / zeta","analyzer_benchtop","V","ZS Xplorer","P"),
("Malvern Panalytical","MicroCal PEAQ-DSC Automated","Differential scanning calorimetry","analyzer_benchtop","V","PEAQ software","P"),
("Unchained Labs","Uncle","Stability screening","analyzer_benchtop","V","Uncle client","R"),
("Unchained Labs","Lunatic","Plate UV/Vis","plate_reader","V","Lunatic client","P"),
("Unchained Labs","Big Kahuna","Formulation automation","liquid_handler","V","LEA software","R"),
("NanoTemper","Prometheus Panta","nanoDSF / DLS","analyzer_benchtop","V","PR.Panta","R"),
("RheoSense","VROC initium one","Automated viscometer","analyzer_benchtop","V","Vendor software","P"),
("Repligen","CTech SoloVPE","Variable-pathlength UV","analyzer_benchtop","V","ViPER","G"),
("Thermo Fisher","NanoDrop One","Micro-volume UV","small","V","Front panel","R"),
("Yokogawa Fluid Imaging","FlowCam 8100","Flow imaging","analyzer_benchtop","V","VisualSpreadsheet","P"),
("Beckman Coulter","HIAC 9703+","Light-obscuration counter","analyzer_benchtop","V","PharmSpec","G"),
("Halo Labs","Aura+","Subvisible particle imaging","analyzer_benchtop","V","Particle Vue","P"),
("Sartorius","Octet R8","Bio-layer interferometry","analyzer_benchtop","R","Ambr data connectivity","P"),
("Cytiva","Biacore 8K","Surface plasmon resonance","analyzer_benchtop","V","Biacore Insight","P"),
("Gyros Protein Technologies","Gyrolab xPand","Microfluidic immunoassay (HCP)","analyzer_benchtop","V","Gyrolab Client","P"),
("Charles River","Endosafe nexgen-PTS","Handheld endotoxin reader","small","V","EndoScan-V","G"),
("Charles River","Endosafe Nexus 200","Robotic endotoxin system","liquid_handler","V","EndoScan-V","G"),
("Lonza","PyroTec PRO","Robotic endotoxin system","liquid_handler","V","WinKQCL","G"),
("bioMérieux","BacT/ALERT 3D","Microbial detection","analyzer_benchtop","R","LIMS link","G"),
("Rapid Micro Biosystems","Growth Direct","Automated microbiology","automated_store","R","LIMS link","G"),
("Thermo Fisher","QuantStudio 7 Pro","Real-time PCR","plate_reader","V","Design & Analysis","G"),
("Bio-Rad","QX600 ddPCR","Droplet digital PCR","analyzer_benchtop","V","QX Manager","P"),
("Molecular Devices","SpectraMax iD5","Multi-mode plate reader","plate_reader","S","SoftMax Pro automation","P"),
("Agilent (BioTek)","Synergy H1","Multi-mode plate reader","plate_reader","S","Gen5 automation","P"),
("BMG Labtech","CLARIOstar Plus","Multi-mode plate reader","plate_reader","S","Remote control interface","P"),
("Tecan","Spark","Multi-mode plate reader","plate_reader","S","SparkControl API","P"),
("Hamilton","Microlab STAR","Liquid handler","liquid_handler","S","Hamilton API","P"),
("Tecan","Fluent","Liquid handler","liquid_handler","S","FluentControl API","P"),
("Beckman Coulter","Biomek i7","Liquid handler","liquid_handler","S","Biomek software API","P"),
("Opentrons","Flex","Liquid handler","liquid_handler","O","Python protocol API","R"),
("Mettler Toledo","SevenExcellence","pH / conductivity meter","small","R","LabX","G"),
("Advanced Instruments","OsmoTECH XT","Osmometer","small","R","Data out","G"),
]
for m in q:
    mfr,model,typ,arch,iface,proto,gmp=m
    src = "hamilton" if model=="Microlab STAR" else ("ambr_an" if model in ("BioAccord LC-MS","Octet R8") else "")
    hw = "C" if iface in ("S","O","I") else ("A" if src=="ambr_an" else "N")
    r(o,mfr,model,typ,arch,"n.a.","a",iface,proto,"N",hw,gmp,src)

# ---------------- Utilities & environment ----------------
o="utilities"
r(o,"MECO","Vapor-compression WFI still","WFI generation","utility_skid","up to about 10 000 L/h","P","I","PLC, OPC","N","C","G")
r(o,"Stilmas","Multiple-effect WFI still","WFI generation","utility_skid","plant scale","P","I","PLC, OPC","N","C","G")
r(o,"BWT","Osmotron purified water","Purified water generation","utility_skid","plant scale","P","I","PLC, OPC","N","C","G")
r(o,"Getinge","GEV steam sterilizer","Autoclave","autoclave","up to about 1 m³ chamber","P","I","PLC","N","C","G")
r(o,"STERIS","VHP 1000ARD","Room bio-decontamination","small","rooms up to about 1000 m³","P","R","Data out","N","N","G",dims=(900,700,1100))
r(o,"Veolia","Sievers M500 TOC","On-line TOC analyzer","analyzer_benchtop","on-line","a","I","Modbus, analog","N","C","G")
r(o,"Mettler Toledo","Thornton M800","Water-quality transmitter","sensor","on-line","a","I","Fieldbus, analog","N","C","G")
r(o,"Lighthouse Worldwide Solutions","ApexR5","Remote particle counter","env_monitor","cleanroom","a","I","Modbus TCP","N","C","G")
r(o,"Particle Measuring Systems","Lasair Pro","Portable particle counter","env_monitor","cleanroom","a","R","Data out","N","N","G")
r(o,"Vaisala","viewLinc monitoring system","Environmental monitoring","env_monitor","facility","a","S","viewLinc API","N","C","G")
r(o,"Sani-Matic","CIP system","Clean-in-place skid","utility_skid","plant scale","P","I","PLC, OPC","N","C","G",dims=(2000,1200,2200))

# ---------------- Orchestration layer ----------------
o="automation_layer"
r(o,"Emerson","DeltaV DCS","Distributed control system","server_rack","plant","a","I","OPC UA / DA, batch","S","A","G","flex2_gne vcontrol","Hosts TruBio and Figurate; simulation tools run the same control code.")
r(o,"Siemens","SIMATIC PCS neo","Distributed control system","server_rack","plant","a","I","OPC UA, MTP orchestration","S","C","G")
r(o,"Rockwell Automation","PlantPAx DCS","Distributed control system","server_rack","plant","a","I","OPC UA, MTP","D","A","G","xplat")
r(o,"ABB","System 800xA","Distributed control system","server_rack","plant","a","I","OPC UA, MTP orchestration","D","A","G","bayer_mtp")
r(o,"Sartorius","Biobrain Supervise","Bioprocess SCADA","server_rack","1 to 32 units","a","I","OPC UA client","G","A","G","biobrain mfcs_shop","Audit trail; ISA-88 recipes; Part 11 support.")
r(o,"Securecell","Lucullus PIMS","Process information management","server_rack","140+ device drivers","a","S","REST API, OPC","G","A","P","lucullus lucullus_rest")
r(o,"Eppendorf","DASware control","Bioprocess SCADA","server_rack","parallel systems","a","I","OPC","G","A","P","bioflo320gmp")
r(o,"Thermo Fisher","TruBio","Bioprocess control software","server_rack","R&D to commercial","a","I","DeltaV","G","A","G","trubio g3lab")
r(o,"Cytiva","Figurate automation","Bioprocess automation library","server_rack","R&D to commercial","a","I","DeltaV or PlantPAx","G","A","G","figurate xplat")
r(o,"Cytiva","UNICORN 7","Chromatography / filtration control","server_rack","bench to production","a","I","OPC-UA, MTP","D","A","G","unicorn gosilico")
r(o,"Körber","Werum PAS-X MES","Manufacturing execution system","server_rack","plant","a","S","Integration APIs","N","C","G")
r(o,"Emerson","Syncade MES","Manufacturing execution system","server_rack","plant","a","S","Integration APIs","N","C","G")
r(o,"AVEVA","PI System","Process historian","server_rack","plant","a","S","PI Web API","N","C","G")
r(o,"Sartorius","SIMCA-online","Multivariate process monitoring","server_rack","plant","a","R","Biobrain link","G","A","G","mfcs_shop")
r(o,"Waters","Empower 3 CDS","Chromatography data system","server_rack","QC lab","a","S","Empower Toolkit","N","C","G")
r(o,"Thermo Fisher","Chromeleon 7 CDS","Chromatography data system","server_rack","QC lab","a","S","Chromeleon SDK","N","C","G")
r(o,"Agilent","OpenLab CDS","Chromatography data system","server_rack","QC lab","a","S","OpenLab APIs","N","C","G")
r(o,"Open source","CADET-Process","Mechanistic process simulator","server_rack","bench to production","a","O","Python","S","N","R","cadet","Open models for chromatography, filtration and hold tanks.")

# ---------------- build ----------------
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
out=[]; seen=set()
for x in rows:
    i=slug(x["mfr"]+" "+x["model"])
    assert i not in seen, i; seen.add(i)
    for k in x["src"]: assert k in SRC, k
    w,d,h = x["dims"] or DIMS[x["arch"]]
    out.append({"id":i,"mfr":x["mfr"],"model":x["model"],"op":x["op"],"type":x["typ"],"arch":x["arch"],
      "scale":x["scale"],"sclass":x["sclass"],"iface":x["iface"],"proto":x["proto"],"twin":x["twin"],
      "hw":x["hw"],"gmp":x["gmp"],"spans":x["spans"],"verified":"confirmed" if x["src"] else "unconfirmed",
      "sources":[{"t":SRC[k][0],"u":SRC[k][1]} for k in x["src"]],"note":x["note"],"w":w,"d":d,"h":h})
with open(sys.argv[1],"w") as f:
    f.write("[\n"+",\n".join(json.dumps(o,ensure_ascii=False) for o in out)+"\n]\n")
print(len(out),"records;", sum(o["verified"]=="confirmed" for o in out),"confirmed")
