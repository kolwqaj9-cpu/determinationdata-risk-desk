// Package ucc9515 is the continuation-statement clock: a financing statement lapses
// five years after filing unless a continuation is filed inside the six-month window
// that opens before the lapse.
//
// The window is the whole point. A continuation filed a day early is ineffective and a
// day late is ineffective, so a screening job that only checks "is there a UCC on file"
// answers the wrong question.
package ucc9515

import "time"

const (
	// LapseYears is the statutory effectiveness period of a financing statement.
	LapseYears = 5
	// WindowMonths is the length of the continuation window measured back from lapse.
	WindowMonths = 6
)

// Lapse returns the date the statement stops being effective.
func Lapse(filed time.Time) time.Time {
	return filed.AddDate(LapseYears, 0, 0)
}

// Window returns the first and last day on which a continuation is effective. Both
// ends are inclusive under the statute's "within six months before" language.
func Window(filed time.Time) (from, to time.Time) {
	to = Lapse(filed)
	return to.AddDate(0, -WindowMonths, 0), to
}

// Timely reports whether a continuation filed at the given time is effective.
func Timely(filed, continuation time.Time) bool {
	from, to := Window(filed)
	c := dateOnly(continuation)
	return !c.Before(dateOnly(from)) && !c.After(dateOnly(to))
}

// DaysToLapse returns whole days remaining before the statement lapses, floored at
// zero. Negative input is treated as already lapsed.
func DaysToLapse(filed, now time.Time) int {
	d := int(Lapse(filed).Sub(now).Hours() / 24)
	if d < 0 {
		return 0
	}
	return d
}

func dateOnly(t time.Time) time.Time {
	y, m, d := t.Date()
	return time.Date(y, m, d, 0, 0, 0, 0, time.UTC)
}
