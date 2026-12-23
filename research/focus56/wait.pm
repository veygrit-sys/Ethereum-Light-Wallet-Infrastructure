dtmc
module reveal
 n : [0..6] init 0;
 seen : bool init false;
 [] n<6 & !seen -> 0.5:(seen'=true)&(n'=n+1) + 0.5:(n'=n+1);
 [] n=6 | seen -> true;
endmodule
