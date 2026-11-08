var runRichards = (function(){ function leaf(){return 1;} return function(){var sum=0; for(var i=0;i<10000;i++)sum += leaf(); if(sum!==10000)throw Error("sum"); }; })();
