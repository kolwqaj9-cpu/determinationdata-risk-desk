// Package sox1099 holds the information-return arithmetic behind the January
// reconciliation: which payment streams have to be reported, when the return has to be
// electronic, and what backup withholding does to a payment that was reported wrong.
//
// The thresholds are the statutory ones. The electronic-filing threshold is the
// ten-return figure that applies to returns for calendar years beginning after 2023;
// it is a parameter rather than a constant of nature, so callers who file for an
// earlier year should pass their own count against EFilingReturns.
package sox1099

// NonemployeeCents is the reporting threshold for non-employee compensation, in cents.
const NonemployeeCents int64 = 60000

// InterestCents is the reporting threshold for interest, in cents.
const InterestCents int64 = 1000

// BackupRatePercent is the backup-withholding rate applied to a missing or wrong TIN.
const BackupRatePercent int64 = 24

// EFilingReturns is the aggregate-return count at or above which filing must be
// electronic for years beginning after 2023.
const EFilingReturns = 10

// Reportable reports whether a non-employee payment stream crosses the threshold.
// The comparison is strict: exactly six hundred dollars is not reportable.
func Reportable(amountCents int64) bool {
	return amountCents > NonemployeeCents
}

// ReportableInterest reports whether an interest payment stream crosses its own,
// much lower, threshold.
func ReportableInterest(amountCents int64) bool {
	return amountCents >= InterestCents && amountCents > 0
}

// EFilingRequired reports whether an aggregate return count forces electronic filing.
func EFilingRequired(returnCount int) bool {
	return returnCount >= EFilingReturns
}

// BackupWithholding returns the amount withheld from a payment, rounded to the
// nearest cent, half away from zero.
func BackupWithholding(paymentCents int64) int64 {
	if paymentCents <= 0 {
		return 0
	}
	// payment * 24 / 100 with half-up rounding, done in integer arithmetic.
	product := paymentCents * BackupRatePercent
	q, r := product/100, product%100
	if r >= 50 {
		q++
	}
	return q
}

// Aggregate sums a year of payments to one payee. It exists so the threshold test is
// applied to the year rather than to a single invoice.
func Aggregate(amounts []int64) int64 {
	var total int64
	for _, a := range amounts {
		if a > 0 {
			total += a
		}
	}
	return total
}
