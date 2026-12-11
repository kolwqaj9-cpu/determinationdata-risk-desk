// Package erisa4a answers the one question a buyer asks first about a retirement plan:
// is this sponsor in the small-plan regime or the large-plan regime, and does the
// eighty-to-ninety-nine relief apply.
//
// The relief is arithmetic, not discretion: a plan with fewer than a hundred
// participants on the first day of the plan year is a small plan, and a plan that
// dropped into the eighty-to-ninety-nine band is treated as small even though it
// covered a hundred or more the year before. Everything else is a large plan.
package erisa4a

// LargePlanFrom is the participant count at which the large-plan regime starts.
const LargePlanFrom = 100

// ReliefLow and ReliefHigh bracket the band that carries prior-year small-plan relief.
const (
	ReliefLow  = 80
	ReliefHigh = 99
)

// LargePlan reports whether a participant count puts the plan in the large-plan regime.
func LargePlan(participants int) bool {
	return participants >= LargePlanFrom
}

// Relief reports whether the prior-year count rescues a plan that has just crossed into
// the large band. It returns the resulting status and whether the relief was the reason.
func Relief(priorYear, current int) (small bool, applies bool) {
	if current >= LargePlanFrom {
		return false, false
	}
	if priorYear >= LargePlanFrom && current >= ReliefLow && current <= ReliefHigh {
		return true, true
	}
	return true, false
}

// Band names the regime a count falls into: "small", "relief" or "large".
func Band(priorYear, current int) string {
	small, applies := Relief(priorYear, current)
	switch {
	case applies:
		return "relief"
	case small:
		return "small"
	default:
		return "large"
	}
}
