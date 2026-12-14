// S.O.K. em Go — saude = iasOnline / totalIas * 100
package main

import "fmt"

func saudeSistema(a, b float64) float64 { return a + b }
func main() { fmt.Println("S.O.K.:", saudeSistema(2, 3)) }
