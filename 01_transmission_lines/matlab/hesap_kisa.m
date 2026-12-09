% EEE453 Mikrodalga Teknikleri - Donem Projesi
% Microstrip hat hesaplamalari
% Ders notlarindaki formuller kullanilmistir.

clear; clc;

%% Verilenler
er = 4.7;           % FR4 dielektrik sabiti
d = 1.6;            % PCB kalinligi (mm)
c = 2.99792458e8;   % Isik hizi (m/s)
f0 = 625e6;         % Circuit #4 frekansi (Hz)
RL = 27;            % Yuk direnci (ohm)

%% 1) Serit genisliklerinin hesaplanmasi

Z1 = sqrt(50*RL);
Zhed = [50 75 35 Z1];
W = zeros(1,4);

fprintf('\nZ0 hedef |    A    |    B    |  W/d   | W (mm)\n');
fprintf('------------------------------------------------\n');

for k = 1:4

    Z0 = Zhed(k);

    A = Z0/60*sqrt((er+1)/2) + ...
        (er-1)/(er+1)*(0.23 + 0.11/er);

    Wd = 8*exp(A)/(exp(2*A)-2);

    B = NaN;

    if Wd > 2

        B = 377*pi/(2*Z0*sqrt(er));

        Wd = 2/pi*(B-1-log(2*B-1) + ...
            (er-1)/(2*er)* ...
            (log(B-1)+0.39-0.61/er));

    end

    W(k) = round(Wd*d*100)/100;

    fprintf('%8.2f | %7.3f | %7.3f | %6.3f | %5.2f\n', ...
        Z0,A,B,Wd,W(k));

end

%% 2) Etkin dielektrik sabiti ve empedans kontrolu

fprintf('\n W (mm) |   ee   | Z0 (ohm)\n');
fprintf('------------------------------\n');

ee = zeros(1,4);
Zk = zeros(1,4);

for k = 1:4

    u = W(k)/d;

    ee(k) = (er+1)/2 + ...
        (er-1)/(2*sqrt(1+12/u));

    if u <= 1

        Zk(k) = 60/sqrt(ee(k))* ...
            log(8/u+u/4);

    else

        Zk(k) = 120*pi/ ...
            (sqrt(ee(k))* ...
            (u+1.393+0.667*log(u+1.444)));

    end

    fprintf(' %6.2f | %6.3f | %8.2f\n', ...
        W(k),ee(k),Zk(k));

end

%% 3) Quarter-wave transformer - Circuit #4

lg = c/(f0*sqrt(ee(4)));

fprintf('\nCIRCUIT #4 - QUARTER WAVE TRANSFORMER\n');
fprintf('--------------------------------------\n');
fprintf('Tasarim frekansi : %.0f MHz\n',f0/1e6);
fprintf('Trafo empedansi  : %.2f ohm\n',Z1);
fprintf('Serit genisligi  : %.2f mm\n',W(4));
fprintf('Dalga boyu       : %.2f mm\n',lg*1000);
fprintf('Hat uzunlugu     : %.2f mm\n',lg/4*1000);

%% 4) Hat uzunluklari

L = [200 200 200 lg/4*1000 105 100];

fprintf('\nHAT UZUNLUKLARI\n');
fprintf('--------------------------------------\n');

for k = 1:6

    fprintf('Circuit #%d : %.2f mm\n',k,L(k));

end

%% 5) Circuit #5 - Short circuit

n = 1:4;

f5 = n*c/(4*0.105*sqrt(ee(1)))/1e6;

fprintf('\nCIRCUIT #5 - SHORT CIRCUIT\n');
fprintf('--------------------------------------\n');
fprintf('Hat empedansi : 50 ohm\n');
fprintf('Serit genisligi : %.2f mm\n',W(1));
fprintf('Hat uzunlugu : 105 mm\n');
fprintf('Rezonans frekanslari : %s MHz\n', ...
    mat2str(round(f5)));

fprintf('Tek n: Zin maksimum\n');
fprintf('Cift n: Zin minimum\n');

%% 6) Circuit #6 - Open circuit

f6 = n*c/(4*0.100*sqrt(ee(1)))/1e6;

fprintf('\nCIRCUIT #6 - OPEN CIRCUIT\n');
fprintf('--------------------------------------\n');
fprintf('Hat empedansi : 50 ohm\n');
fprintf('Serit genisligi : %.2f mm\n',W(1));
fprintf('Hat uzunlugu : 100 mm\n');
fprintf('Rezonans frekanslari : %s MHz\n', ...
    mat2str(round(f6)));

fprintf('Tek n: Zin minimum\n');
fprintf('Cift n: Zin maksimum\n');

%% 7) Final tasarim tablosu

fprintf('\nFINAL DESIGN RESULTS\n');
fprintf('----------------------------------------------\n');
fprintf('Circuit | Z0 (ohm) | W (mm) | L (mm)\n');
fprintf('----------------------------------------------\n');

for k = 1:3

    fprintf('   #%d   | %8.2f | %6.2f | %7.2f\n', ...
        k,Zk(k),W(k),L(k));

end

fprintf('   #4   | %8.2f | %6.2f | %7.2f\n', ...
    Zk(4),W(4),L(4));

fprintf('   #5   | %8.2f | %6.2f | %7.2f\n', ...
    Zk(1),W(1),L(5));

fprintf('   #6   | %8.2f | %6.2f | %7.2f\n', ...
    Zk(1),W(1),L(6));

fprintf('----------------------------------------------\n');
