extends Node2D

const INK := Color("#101923")
const PANEL := Color("#202d39")
const EDGE := Color("#495d68")
const PAPER := Color("#eff4e4")
const MINT := Color("#8affd1")
const GOLD := Color("#ffdc82")
const RED := Color("#ffa894")

var phase := "ready"
var hits := 0
var reduced := false
var font: FontFile


func _ready() -> void:
	font = ThemeDB.fallback_font.duplicate() as FontFile
	font.antialiasing = TextServer.FONT_ANTIALIASING_NONE


func show_phase(next: String, count: int, motion_reduced: bool) -> void:
	phase = next
	hits = count
	reduced = motion_reduced
	queue_redraw()


func _draw() -> void:
	var accent: Color = {"ready":MINT,"windup":GOLD,"hit":GOLD,"miss":RED,"recovery":PAPER}[phase]
	var caption: String = {"ready":"READY","windup":"WINDUP","hit":"HIT","miss":"MISS","recovery":"RECOVERY"}[phase]
	draw_rect(Rect2(10,10,120,28),INK)
	draw_rect(Rect2(10,10,120,28),EDGE,false)
	draw_rect(Rect2(10,10,3,28),MINT)
	draw_string(font,Vector2(19,27),"STRIKE PRACTICE",HORIZONTAL_ALIGNMENT_LEFT,-1,10,PAPER)
	draw_rect(Rect2(213,10,97,28),PANEL)
	draw_rect(Rect2(213,10,97,28),EDGE,false)
	draw_string(font,Vector2(220,22),caption,HORIZONTAL_ALIGNMENT_LEFT,-1,9,accent)
	draw_string(font,Vector2(220,34),"HITS %02d" % hits,HORIZONTAL_ALIGNMENT_LEFT,-1,8,PAPER)
	draw_rect(Rect2(10,154,300,16),INK)
	draw_rect(Rect2(10,154,300,16),EDGE,false)
	var motion := "LOW" if reduced else "FULL"
	draw_string(font,Vector2(16,165),"A/D MOVE    SPACE STRIKE    R RESET    M FX " + motion,
		HORIZONTAL_ALIGNMENT_LEFT,-1,8,PAPER)
