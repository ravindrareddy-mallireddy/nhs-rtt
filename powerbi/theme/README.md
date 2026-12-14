# NHS RTT Power BI theme

`NHS_RTT_theme.json` gives every visual one consistent look: NHS blue (#005EB8) for the focus series, grey for the benchmark
(England), NHS red (#DA291C) as the warning colour, white rounded cards on a light grey page, large dark-blue card numbers.

Import in Power BI (Desktop or Web): View/Design tab > Themes > Browse for themes (Web: Import theme) > pick this file.

After importing, two things still need doing by hand because themes cannot set them:
1. Colour the "52+ weeks" bar red (Format > Bars > Colors > Show all > 52+ weeks).
2. Sort the Specialty bars from worst to best.
