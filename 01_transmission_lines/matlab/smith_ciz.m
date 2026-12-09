% EEE453 - Smith chart uzerinde beklenen S11 (ve S22) egrisi
% devre'yi sec, calistir. Toolbox gerekmez (MATLAB Mobile / Octave).
% Isaretler: o = 10 MHz (baslangic), * = onemli frekanslar.
% Frekans arttikca egri saat yonunde doner.
clear; clc; close all;
devre = 2;           % 1..6
Lt    = 0;           % #4/#5 toprak teli (H), or. 5e-9

%% Verilenler
er = 4.7;  d = 1.6;  tand = 0.02;
sigma = 5.8e7;  mu0 = 4*pi*1e-7;
c  = 2.99792458e8;  Zp = 50;  RL = 27;  f0 = 625e6;
Zlist = [50 75 35 sqrt(50*27) 50 50];
Zh = Zlist(devre);

%% Genislik, ee, Z0
A  = Zh/60*sqrt((er+1)/2) + (er-1)/(er+1)*(0.23 + 0.11/er);
Wd = 8*exp(A)/(exp(2*A) - 2);
if Wd > 2
    B  = 377*pi/(2*Zh*sqrt(er));
    Wd = 2/pi*(B - 1 - log(2*B - 1) + (er-1)/(2*er)*(log(B - 1) + 0.39 - 0.61/er));
end
W  = round(Wd*d*100)/100;
u  = W/d;
ee = (er+1)/2 + (er-1)/2/sqrt(1 + 12/u);
if u <= 1
    Z0 = 60/sqrt(ee)*log(8/u + u/4);
else
    Z0 = 120*pi/(sqrt(ee)*(u + 1.393 + 0.667*log(u + 1.444)));
end

%% Boy ve onemli frekanslar
switch devre
    case {1, 2, 3}, l = 0.200;
    case 4,         l = c/(4*f0*sqrt(ee));
    case 5,         l = 0.105;
    case 6,         l = 0.100;
end
f1 = c/(4*l*sqrt(ee));                       % l = lambda_g/4 frekansi
fm = [f1 2*f1 3*f1];
fm = fm(fm <= 1.5e9);
f  = [linspace(10e6, 1.5e9, 3000) fm];
[f, ix] = sort(f);

%% Kayipli hat ve giris empedansi
w   = 2*pi*f;
ad  = w/c*er*(ee-1)*tand/(2*sqrt(ee)*(er-1));
ac  = sqrt(w*mu0/(2*sigma))/(Z0*W*1e-3);
Zs  = 2*ac*Z0 + 1j*w*Z0*sqrt(ee)/c;
Yp  = 2*ad/Z0 + 1j*w*sqrt(ee)/(Z0*c);
gl  = sqrt(Zs.*Yp)*l;
Zc  = sqrt(Zs./Yp);
t   = tanh(gl);
switch devre
    case {1, 2, 3}, ZL = Zp*ones(size(f));
    case 4,         ZL = RL + 1j*w*Lt;
    case 5,         ZL = 1j*w*Lt;
end
if devre == 6
    Zin = Zc./t;
else
    Zin = Zc.*(ZL + Zc.*t)./(Zc + ZL.*t);
end
G = (Zin - Zp)./(Zin + Zp);                  % S11

%% Smith chart cizgileri
figure; hold on; axis equal; axis off;
q = linspace(0, 2*pi, 400);
gri = [0.75 0.75 0.75];
for r = [0 0.2 0.5 1 2 5]                    % sabit direnc cemberleri
    plot(r/(1+r) + cos(q)/(1+r), sin(q)/(1+r), 'Color', gri);
end
for x = [0.2 0.5 1 2 5 -0.2 -0.5 -1 -2 -5]  % sabit reaktans yaylari
    p = 1 + 1j/x + exp(1j*q)/abs(x);
    p(abs(p) > 1.001) = NaN;
    plot(real(p), imag(p), 'Color', gri);
end
plot([-1 1], [0 0], 'Color', gri);
text(-1.12, 0, 'K.D.');  text(1.03, 0, 'A.D.');  text(0.02, 0.05, '50');
text(-0.15, 0.85, 'enduktif');  text(-0.15, -0.85, 'kapasitif');

%% Egri
plot(real(G), imag(G), 'b', 'LineWidth', 1.5);
if devre <= 3
    plot(real(G), imag(G), 'r--', 'LineWidth', 1);   % S22 = S11
end
plot(real(G(1)), imag(G(1)), 'ko', 'MarkerFaceColor', 'g');
% ayni yere dusen frekanslari tek etikette topla
fl = [10e6 fm];  gp = [];  et = {};
for k = 1:numel(fl)
    i = find(abs(f - fl(k)) == min(abs(f - fl(k))), 1);
    j = find(abs(gp - G(i)) < 0.08, 1);
    if isempty(j)
        gp(end+1) = G(i);  et{end+1} = sprintf('%.0f', fl(k)/1e6);
    else
        et{j} = [et{j} sprintf('/%.0f', fl(k)/1e6)];
    end
    if k > 1, plot(real(G(i)), imag(G(i)), 'k*', 'MarkerSize', 8); end
end
for j = 1:numel(gp)
    if abs(gp(j)) > 0.3
        p = gp(j)*0.72;                       % kenardaki noktalar: etiket iceride
    else
        p = gp(j) + 0.05 + 0.1j*(2*mod(j,2) - 1);
    end
    text(real(p), imag(p), [et{j} ' MHz']);
end
ad6 = {'50 ohm hat', '75 ohm hat', '35 ohm hat', 'L/4 trafo', 'kisa devre', 'acik devre'};
if devre <= 3
    title(sprintf('Devre #%d: %s, S11 (mavi) = S22 (kirmizi)', devre, ad6{devre}));
else
    title(sprintf('Devre #%d: %s, S11', devre, ad6{devre}));
end
fprintf('Devre #%d: l=lambda_g/4 frekansi %.1f MHz\n', devre, f1/1e6);
