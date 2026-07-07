# Referencias tecnicas iniciales

## Simulador

- 5G-LENA, sitio oficial: <https://cttc-lena.gitlab.io/5g-lena-website/>
- Funciones soportadas: <https://cttc-lena.gitlab.io/nr/html/features.html>
- Manual/API de la version utilizada: <https://cttc-lena.gitlab.io/nr/html/>
- API de perfiles 5QI: <https://cttc-lena.gitlab.io/nr/html/classns3_1_1_nr_qos_flow.html>
- Repositorio oficial: <https://gitlab.com/cttc-lena/nr>
- ns-3: <https://www.nsnam.org/>

## Especificaciones base

- 3GPP TS 38.300, descripcion general de NR y NG-RAN.
- 3GPP TS 38.211, canales fisicos y modulacion NR.
- 3GPP TS 38.214, procedimientos de capa fisica para datos.
- 3GPP TS 23.501, arquitectura del sistema 5G y QoS, tabla 5.7.4-1:
  <https://www.etsi.org/deliver/etsi_ts/123500_123599/123501/18.12.00_60/ts_123501v181200p.pdf>
- 3GPP TR 38.901, modelos de canal entre 0.5 y 100 GHz.

## Trazabilidad del escenario

El archivo compilado `scratch/urllc-embb-bwp.cc` se genera de manera
determinista desde el ejemplo oficial `cttc-nr-demo.cc`, conservando su licencia
GPL-2.0-only. `scripts/prepare_scenario.py` documenta y verifica las
modificaciones aplicadas. Esto permite actualizar la dependencia sin ocultar
divergencias de API y evita presentar el ejemplo upstream como codigo propio.
