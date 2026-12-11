// Package sba7a applies small-business size standards with affiliation.
//
// A size standard is expressed either in average annual receipts or in employee count,
// and the standard that applies is the one for the industry, not the one for the
// applicant. Affiliation is the part sellers get wrong: the receipts of affiliates are
// added to the applicant's, so a "small" company inside a group is measured as the group.
package sba7a

// Total sums receipts across an affiliation group, ignoring non-positive entries.
func Total(receipts []int64) int64 {
	var sum int64
	for _, r := range receipts {
		if r > 0 {
			sum += r
		}
	}
	return sum
}

// Small reports whether the affiliation group's combined receipts fit under a dollar
// size standard expressed in millions.
func Small(receipts []int64, limitMillions int64) bool {
	if limitMillions <= 0 {
		return false
	}
	return Total(receipts) <= limitMillions*1_000_000
}

// EmployeesSmall reports whether the combined employee count fits under an employee-based
// size standard.
func EmployeesSmall(counts []int, limit int) bool {
	if limit <= 0 {
		return false
	}
	var sum int
	for _, c := range counts {
		if c > 0 {
			sum += c
		}
	}
	return sum <= limit
}

// Headroom returns the receipts remaining under the standard, floored at zero. It is the
// number a bid decision actually turns on, because a group just under the line cannot
// absorb an acquisition.
func Headroom(receipts []int64, limitMillions int64) int64 {
	limit := limitMillions * 1_000_000
	h := limit - Total(receipts)
	if h < 0 {
		return 0
	}
	return h
}
