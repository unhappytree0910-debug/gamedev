class_name ExpeditionCatalog
extends RefCounted

const ROUTES = [
	{
		"id": "cinder-basin", "sector": "04", "coords": "32.14° N  /  08.76° E",
		"exposure": "moderate", "minutes": 14, "readiness": 78,
		"image": preload("res://assets/locations/cinder-basin.webp"),
		"en": {
			"name": "Cinder Basin",
			"objective": "Recover the signal from an abandoned survey relay.",
			"brief": "Follow the old cableway into the caldera. Log the relay’s last transmission and return before the geothermal vents reopen.",
		},
		"ko": {
			"name": "잿불 분지",
			"objective": "버려진 탐사 중계소에서 끊긴 신호를 되찾으세요.",
			"brief": "오래된 삭도를 따라 칼데라 안으로 내려갑니다. 중계소의 마지막 송신 내용을 기록하고 지열 분출구가 다시 열리기 전에 귀환하세요.",
		},
	},
	{
		"id": "glasswater-shelf", "sector": "07", "coords": "71.02° N  /  19.48° E",
		"exposure": "low", "minutes": 9, "readiness": 92,
		"image": preload("res://assets/locations/glasswater-shelf.webp"),
		"en": {
			"name": "Glasswater Shelf",
			"objective": "Map the ice shelf before the next tide passes through.",
			"brief": "Cross the marked ice corridor and sample the three shoreline sensors. Upload the readings from the station on the far bank.",
		},
		"ko": {
			"name": "유리물 빙붕",
			"objective": "다음 조수가 밀려오기 전에 빙붕 지형을 기록하세요.",
			"brief": "표시된 얼음 통로를 건너 해안 센서 세 곳의 자료를 채집합니다. 반대편 관측소에서 수집한 측정값을 전송하세요.",
		},
	},
	{
		"id": "obsidian-ridge", "sector": "12", "coords": "49.63° N  /  43.25° W",
		"exposure": "high", "minutes": 21, "readiness": 54,
		"image": preload("res://assets/locations/obsidian-ridge.webp"),
		"en": {
			"name": "Obsidian Ridge",
			"objective": "Reach the cliff beacon and calibrate its weather antenna.",
			"brief": "Climb the lee side of the ridge during the clear interval. Calibrate the cliff beacon and record a full weather sweep before descending.",
		},
		"ko": {
			"name": "흑요석 능선",
			"objective": "절벽 관측 표지에 도달해 기상 관측 안테나를 보정하세요.",
			"brief": "바람이 잦아들면 바람을 등진 사면을 따라 올라갑니다. 절벽 관측 표지를 보정하고 전체 기상 관측 자료를 기록한 뒤 내려오세요.",
		},
	},
]

const LABELS = {
	"en": {
		"expeditions": "Expeditions", "log": "Flight log", "language": "한국어",
		"motion_on": "Motion on", "motion_off": "Motion off", "motion_help": "Toggle reduced motion",
		"intro": "Select a route to review its survey plan.", "routes": "AVAILABLE ROUTES", "sector": "OUTER REACH / SECTOR %s",
		"minutes": "%02d min", "short_minutes": "%dm", "exposure": "EXPOSURE", "eta": "EST. TIME", "open": "Open briefing",
		"low": "Low", "moderate": "Moderate", "high": "High", "queued": "Queued",
		"short_low": "Low", "short_moderate": "Mod", "short_high": "High",
		"hint_switch": "↑ / ↓  Select route", "hint_open": "Enter  Briefing",
		"briefing": "EXPEDITION BRIEFING", "readiness": "EQUIPMENT READINESS", "close": "Close",
		"queue": "Queue expedition", "already_queued": "Already queued", "queued_note": "%s added to Flight log.",
		"log_intro": "Expeditions queued during this session.", "empty": "No expeditions queued",
		"empty_note": "Open a route briefing to queue your first expedition.", "back": "Back to expeditions",
		"log_count": "%d queued",
	},
	"ko": {
		"expeditions": "탐사", "log": "비행 기록", "language": "EN",
		"motion_on": "모션 켜짐", "motion_off": "모션 꺼짐", "motion_help": "모션 감소 설정 전환",
		"intro": "탐사 계획을 확인할 경로를 선택하세요.", "routes": "탐사 경로", "sector": "외곽 지대 / 구역 %s",
		"minutes": "%d분", "short_minutes": "%d분", "exposure": "위험도", "eta": "예상 시간", "open": "브리핑 열기",
		"low": "낮음", "moderate": "보통", "high": "높음", "queued": "등록됨",
		"short_low": "낮음", "short_moderate": "보통", "short_high": "높음",
		"hint_switch": "↑ / ↓  경로 선택", "hint_open": "Enter  브리핑",
		"briefing": "탐사 브리핑", "readiness": "장비 준비도", "close": "닫기",
		"queue": "탐사 등록", "already_queued": "이미 등록됨", "queued_note": "%s 경로를 비행 기록에 추가했습니다.",
		"log_intro": "이번 세션에 등록한 탐사 경로입니다.", "empty": "등록된 탐사 경로가 없습니다",
		"empty_note": "경로 브리핑을 열어 첫 탐사를 등록하세요.", "back": "탐사로 돌아가기",
		"log_count": "%d건 등록",
	},
}


static func label(key: String, locale: String) -> String:
	return LABELS.get(locale, LABELS.en).get(key, key)


static func route_text(route: Dictionary, key: String, locale: String) -> String:
	return route.get(locale, route.en)[key]
