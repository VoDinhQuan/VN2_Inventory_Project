"""Exact whitespace edits for Phase13 prose only; preserve code/paths and all V1 files."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[2]
NAMES=['PHASE13_PLAN.md','PHASE13_AUDIT.md','PHASE13_COMPLETION_REPORT.md','V2_RESEARCH_PLAN.md','V2_EXPERIMENT_PROTOCOL.md','V2_ACCEPTANCE_CRITERIA.md','V2_IMPLEMENTATION_ROADMAP.md','V2_KNOWN_ISSUES.md']


def main() -> None:
    changes={
        'derivedN':'N theo dữ liệu','vàtests':'và tests','featureflags':'feature flags','inputschema':'input schema',
        'Configdriven factories':'Factories nhận config','nestedtrainer':'trainer theo nested validation',
        'officialadapter':'official adapter','vàcounterfactualcontroller':'và bộ điều khiển mô phỏng',
        'experimenttracking':'experiment tracking','V2folds':'V2 folds','selectioncutoffs':'selection cutoffs',
        'statisticalscope':'statistical scope','SeparateV2DB':'DB V2 riêng','actualresults':'kết quả thực',
        'versionedcomparisons':'so sánh có phiên bản','timedscripts':'kịch bản có thời lượng dự kiến',
        'trongfindingregister':'trong finding register','gate report':'gate report','rootstatus':'root status',
        'samplerseed':'sampler seed','modelseed':'model seed','state/pipeline':'state/pipeline',
        'Snapshotworkingbytes':'Snapshot working bytes','Fullsuite':'Full suite','freshQA':'fresh QA','testpass':'test pass',
        'researchgap':'research gap','OfficialTest':'Official Test','DataAudit':'Data Audit','CRCpass':'CRC pass',
        'GitHubconnector':'GitHub connector','fromGit':'from Git','từGit':'từ Git','Commit4083':'Commit 4083',
        'so68bdf2fb':'so 68bdf2fb','Outputmới':'Output mới','trongreports':'trong reports','vàprocessed':'và processed',
        'đèdata':'đè data','Same-orderparity':'Same-order parity','all599':'all 599','maxdiff0':'max diff 0',
        'DBintegrityok':'DB integrity ok','FK0':'FK 0','artifacthashes':'artifact hashes','metricchecks':'metric checks',
        'metricprovenance':'metric provenance','12pagesAppTest':'12 pages AppTest','browservisual':'browser visual',
        'Thesisread-onlycheck':'Thesis read-only check','cleanvenvretrain':'clean venv retrain','cleanretrain':'clean retrain',
        'codeclone':'code clone','bareclone':'bare clone','assetbundle':'asset bundle','oldQA':'old QA',
        'fullrestore':'full restore','notebook3files':'notebook 3 files','codecells':'code cells','Secretpatternscan':'Secret pattern scan',
        'pipcheck':'pip check','CVEaudit':'CVE audit','chứngnhận':'chứng nhận','giảmcost':'giảm cost','fillthấp':'fill thấp',
        'thấphơn':'thấp hơn','khôngtune':'không tune','khôngkiểm':'không kiểm','khôngcó':'không có',
        'không8':'không 8','khôngtự':'không tự','chốtbudget':'chốt budget','theocutoff':'theo cutoff',
        'modelseeds':'model seeds','modelseed':'model seed','samplerseed':'sampler seed','effectiveYAML':'effective YAML',
        'Fullsuite':'Full suite','configdriven':'config-driven','effectiveknobs':'effective knobs',
        'writeonce':'write-once','actualCOMPLETE':'actual COMPLETE','mainbudget':'main budget',
        'trướcouter':'trước outer','trướccutoff':'trước cutoff','trướcPhase':'trước Phase','trongPhase':'trong Phase',
        'từngphase':'từng phase','ownerPhase':'owner Phase','Highcontainment':'High containment',
        'sourcehash':'source hash','filehashes':'file hashes','sourceinventory':'source inventory',
        'targetalignment':'target alignment','futureperturbation':'future perturbation','frozenrunner':'frozen runner',
        'canonicalV1':'canonical V1','canonicalguard':'canonical guard','publichelper':'public helper',
        'supportedCLI':'supported CLI','cóguard':'có guard','cóownerphase':'có owner phase','ownerphase':'owner phase',
        'API/key':'API/key','constantCatBoost':'constant CatBoost','CatBoostconstantpool':'CatBoost constant pool',
        'constantfallback':'constant fallback','constantpool':'constant pool','early-subset':'early-subset',
        'nhậngiảmcost':'nhận giảm cost','serviceconstraint':'service constraint','servicefeasibility':'service feasibility',
        'servicefeasible':'service feasible','no feasiblecandidate':'no feasible candidate','nofeasible':'no feasible',
        'outerweights':'outer weights','policygrid':'policy grid','globaloptimum':'global optimum','globalfrontier':'global frontier',
        'empiricalPareto':'empirical Pareto','sameorderparity':'same-order parity','Same-orderV1parity':'Same-order V1 parity',
        'timeblock':'time block','matchedsupport':'matched support','groupcandidates':'group candidates',
        'single-policyapproach':'single-policy approach','rawtarget':'raw target','observedtarget':'observed target',
        'rawfiles':'raw files','store/productaggregates':'store/product aggregates','fieldnames':'field names',
        'Raw≠latent':'Raw ≠ latent','latenttruth':'latent truth','groundtruth':'ground truth','demand0':'demand 0',
        'seedmatrix':'seed matrix','thresholds':'thresholds','COMPLETE/family':'COMPLETE/family','16sets':'16 sets',
        'cost/fillrows':'cost/fill rows','claims':'claims','V1filehashes':'V1 file hashes',
        'constraintviolation':'constraint violation','fallbackcount':'fallback count','dataset/hash':'dataset/hash',
        'modelmetadata':'model metadata','familyparams':'family params','selectedparams':'selected params',
        'forecastkeys':'forecast keys','foldlogs':'fold logs','sourcefile':'source file','policyinner':'policy inner',
        'modelchoice':'model choice','scenariojointdependence':'scenario joint dependence','jointuncertainty':'joint uncertainty',
        'seed-aware':'seed-aware','registrycontract':'registry contract','DBV2riêng':'DB V2 riêng','DBV1':'DB V1',
        'chưacó':'chưa có','chưađưa':'chưa đưa','chưađược':'chưa được','chưađo':'chưa đo','chưa cófallback':'chưa có fallback',
        'khôngV2':'không V2','V2models':'V2 models','V2factory':'V2 factory','V2write':'V2 write','V2Official':'V2 Official',
        'V1results':'V1 results','V1simulator':'V1 simulator','V1paths':'V1 paths','V1thesis':'V1 thesis',
        'V2thesis':'V2 thesis','V2results':'V2 results','V2title':'V2 title','V2RQ':'V2 RQ','V2seed':'V2 seed',
        'modeltestmới':'model test mới','fulltext':'full text','fullCartesian':'full Cartesian','fullCartesian':'full Cartesian',
        'candidategrid':'candidate grid','basicset':'basic set','policycomparison':'policy comparison',
        'purepolicy':'pure policy','selectedfamilies':'selected families','negativecontrol':'negative control',
        'calibrationCSV':'calibration CSV','Full features':'Full features','Half-widthquantile':'Half-width quantile',
        'Compositepolicy':'Composite policy','compositepolicy':'composite policy','causalgroupassignments':'causal group assignments',
        'innerfeasibility':'inner feasibility','innerfeasible':'inner feasible','globalinner':'global inner',
        'candidate_id':'candidate_id','store/productaggregates':'store/product aggregates','cùngscope':'cùng scope',
        'macroclauses':'macroclauses','plotraw':'plot raw','đánhgiá':'đánh giá','giảithích':'giải thích',
        'dữliệu':'dữ liệu','bằngchứng':'bằng chứng','táihiện':'tái hiện','giớihạn':'giới hạn','kếtquả':'kết quả',
        'thuậttoán':'thuật toán','quytrình':'quy trình','thínghiệm':'thí nghiệm','thựcnghiệm':'thực nghiệm',
        'triểnkhai':'triển khai','chấpthuận':'chấp thuận','phạmvi':'phạm vi','thờigian':'thời gian',
        'nghiêncứu':'nghiên cứu','môphỏng':'mô phỏng','lịchsử':'lịch sử','điềukiện':'điều kiện',
        'phươngpháp':'phương pháp','phùhợp':'phù hợp','chothấy':'cho thấy','nguyêntắc':'nguyên tắc',
        'thôngtin':'thông tin','cánhân':'cá nhân','ngườidùng':'người dùng','tiêuchí':'tiêu chí','nghiệmthu':'nghiệm thu',
        'phụthuộc':'phụ thuộc','giátrị':'giá trị','hợplệ':'hợp lệ','tiềnnăng':'tiềm năng','hoànthành':'hoàn thành',
        'tựđộng':'tự động','côngkhai':'công khai','phânphối':'phân phối','quyềnphân':'quyền phân',
        'đượcliệtkê':'được liệt kê','ngàynộp':'ngày nộp','lưuđúng':'lưu đúng','nếuđã':'nếu đã',
        'thốngkê':'thống kê','nhữnggì':'những gì','đốichiếu':'đối chiếu','tươnglai':'tương lai','lýdo':'lý do',
        'kinhdoanh':'kinh doanh','hoạtđộng':'hoạt động','trướckhi':'trước khi','saukhi':'sau khi',
        'chuẩnbị':'chuẩn bị','bảovệ':'bảo vệ','luậnvăn':'luận văn','cấu hìnhđã':'cấu hình đã',
        'đượcphép':'được phép','khôngphải':'không phải','mẫutrường':'mẫu trường','theoartifacts':'theo artifacts',
        'trườngtemplate':'template trường','timebudget':'time budget','actualtrials':'actual trials',
        'hạtarget':'hạ target','bỏSKU':'bỏ SKU','mọiSKU':'mọi SKU','cắtSKU':'cắt SKU','basicset':'basic set',
        'chi phí1':'chi phí 1','checksumvalue':'checksum value','framecounts':'frame counts','runtimepilot':'runtime pilot',
        'new Official decisions':'new Official decisions','dừngPhase':'dừng Phase','sangPhase':'sang Phase',
        'JSONmetadata':'JSON metadata','khôngglobal':'không global','chưaMC':'chưa MC','nhiềuseed':'nhiều seed',
    }
    units=r'(findings|Critical|High|Medium|Low|files|MiB|GiB|tests|failures|errors|skips|warnings|giây|observations|pairs|stores|products|weeks|checks|rows|bundles|bundle|sets|cells|mismatch|metric|tables|bindings|chapters|questions|downloads|interactions|pages|trials|seeds|cores|threads|parallelfits|logicalCPU|codecells|phút|câu|chương|trang|tuần|tệp|nhóm|mục|candidates|s\b)'
    def prose(chunk: str) -> str:
        if chunk.startswith(('```','`','](','http')):return chunk
        for old,new in sorted(changes.items(),key=lambda item:-len(item[0])):chunk=chunk.replace(old,new)
        chunk=re.sub(r'(?<=\d)(?='+units+r')',' ',chunk)
        chunk=re.sub(r'\b(Phase|Ngày|ngày|source|zero|False|True|coverage|factor|trees|workers|threads|seed|RAM|alpha|k)(?=\d)',r'\1 ',chunk)
        chunk=re.sub(r'(?<=[,:;])(?=[A-Za-zÀ-ỹ])',' ',chunk)
        return chunk
    for name in NAMES:
        path=ROOT/'docs'/name
        text=path.read_text(encoding='utf-8')
        chunks=re.split(r'(```[\s\S]*?```|`[^`\n]+`|\]\([^)]*\)|https?://[^\s]+)',text)
        path.write_text(''.join(prose(c) for c in chunks),encoding='utf-8')
    print('Formatted Phase13 prose only; source snippets and V1 files preserved')


if __name__=='__main__':main()
