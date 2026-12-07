# work_kmong_pwa — 현장기록 자동화 웹앱(PWA) 배포 패키지

크몽 상품 B(현장기록 자동화)의 **웹앱 배포용 폴더**입니다. 아직 배포하지 않았습니다(심사 중).
승인 후 이 폴더를 그대로 정적 호스팅에 올리면 됩니다.

## 들어 있는 파일
```
index.html                  앱 본체 (CSP·manifest·SW 등록·공유 수신 포함)
manifest.webmanifest        앱 이름/아이콘/standalone/share_target
sw.js                       앱 셸 사전 캐시 · 버전 기반 업데이트
icons/icon-192.png          홈 화면 아이콘
icons/icon-512.png
icons/icon-maskable-512.png 안드로이드 마스크용(안전 영역 여백 큼)
icons/apple-touch-icon.png  아이폰 홈 화면 아이콘(180)
```

## 배포 방법 (GitHub Pages 기준)
1. 새 저장소(예: `field-log`)를 만들고 이 폴더의 파일을 **루트에** 올립니다.
2. 저장소 Settings → Pages → Branch: `main` / root → 저장.
3. `https://<계정>.github.io/field-log/` 가 열리는지 확인합니다.
   - 모든 경로가 **상대경로**(`./`)라 하위 폴더 배포에서도 그대로 동작합니다.
4. 폰 크롬으로 열어 ⋮ → 홈 화면에 추가 → 전체 화면으로 열리는지, 비행기 모드에서도 열리는지 확인.
5. 아이폰 사파리에서 공유 → 홈 화면에 추가 → 기록이 유지되는지 확인.
6. 주소를 **구매자 안내서 PDF**(`downloads/크몽_상품B_구매자_안내서_v2.pdf`)의 `[배포 후 웹앱 주소 입력]` 자리에 넣고 다시 PDF로 내보냅니다.

주의: GitHub Pages는 `계정.github.io` 한 origin을 여러 저장소가 공유합니다. 다른 앱과 `localStorage`·캐시가 섞이지 않도록 이 앱은 키를 `siteLog.v1`, 캐시를 `siteLog-2.0.0`으로 고정해 두었습니다.
소스 노출이 걸린다면 비공개 저장소 + Cloudflare Pages/Netlify로 같은 파일을 올려도 됩니다.

## 업데이트할 때
- `index.html`은 오프라인 HTML과 **같은 코드**입니다. 수정은 `build/v2/app.js` → `build/v2/build.py` 실행으로 양쪽에 반영합니다.
- 앱 버전을 올리면 `sw.js`의 `VERSION`·`CACHE_VER`도 함께 올립니다. 그래야 구매자 화면에 "업데이트" 배너가 뜹니다.
- `localStorage` 키(`siteLog.v1`)는 **절대 바꾸지 않습니다.** 바꾸면 구매자 기록이 사라진 것처럼 보입니다.

## 확인된 동작 (2026-12-07 테스트)
- 콘솔 오류 0건, manifest 필수 필드·share_target·아이콘 3종 정상, SW 등록·앱 셸 캐시·오프라인 재열기 정상
- `?text=` 공유 수신 시 자동 채우기 정상
- 탭 해시 뒤로가기, A4 인쇄(세로/가로 자동), CSV/JSON 내보내기·복원 정상
