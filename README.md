<!-- Improved compatibility of back to top link: See: https://github.com/othneildrew/Best-README-Template/pull/73 -->
<a id="readme-top"></a>
<!--
*** Thanks for checking out the Best-README-Template. If you have a suggestion
*** that would make this better, please fork the repo and create a pull request
*** or simply open an issue with the tag "enhancement".
*** Don't forget to give the project a star!
*** Thanks again! Now go create something AMAZING! :D
-->

<!-- TABLE OF CONTENTS -->
<details>
  <summary>Índice</summary>
  <ol>
    <li>
      <a href="#sobre-o-projeto">Sobre o Projeto</a>
      <ul>
        <li><a href="#recursos">Recursos</a></li>
      </ul>
    </li>
    <li>
      <a href="#prerequisitos">Prerequisitos</a>
    </li>
    <li><a href="#usando">Usando</a>
      <ul>
        <li><a href="#executando">Executando</a></li>
        <li><a href="#funcionalidades">Funcionalidades</a></li>
      </ul>
    </li>
  </ol>
</details>



<!-- ABOUT THE PROJECT -->
## Sobre o Projeto

Esse projeto é o trabalho 2 da disciplina SSC0715 - Sensores Inteligentes. É um reconhecedor visual do número identificador em etiqueta, em tempo real, a partir da visão de uma câmera. O processamento das imagens é feito em python com OpenCV e EasyOCR realiza o reconhecimento do número.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

### Recursos

Softwares e bibliotecas utilizados no projeto.

#### Software

* [![Python][Python-badge]][python-url]
* [![OpenCV][OpenCV-badge]][opencv-url]
* [EasyOCR](https://www.jaided.ai/easyocr/)

#### Sensor

Câmera.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- GETTING STARTED -->
## Prerequisitos

Para obter uma cópia do projeto, siga os passos:

1. Clone do repositório
   ```sh
   git clone https://github.com/Matheus-Ponciano/Sensores-Digits-TP02.git
   ```
2. Instalar pacotes pip 
   ```sh
   pip install numpy easyocr matplotlib opencv-python
   ```
3. Mudar o url do git remoto para evitar push para o projeto base remote url
   ```sh
   git remote set-url origin github_username/repo_name
   git remote -v # confirmar mudança
   ```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- USAGE EXAMPLES -->
## Usando

### Executando

Para executar o projeto, siga os passos:

1. Execute o script ./digit_recognize_opencv.py. Pegará automaticamente o feed da câmera e carregará o reconhecedor do EasyOCR.
2. Duas janelas abrirão, uma com a visão da câmera e o número identificado (Multi-Digit ESP32 Recognition), e outra com a etiqueta e o número identificado.

### Funcionalidades

Enquanto estiver funcionando, o script tentará encontrar uma etiqueta de identificação dos dispositivos da sala. Para isso, é aplicado um thresholding Otsu de binarização invertida na imagem para transformá-la em preto e branco. É aplicado então um identificador de contorno para determinar a caixa delimitadora da etiqueta. É feita então uma seleção da imagem nessa etiqueta, obtendo-se uma imagem com zoom. É aplicado um thresholding adaptativo gausseano para detecção de contornos dos dígitos presentes. Os dígitos reconhecidos serão então agrupados em um número exibido na parte inferior da janela "Numbers" e as caixas delimitadoras encontradas serão demarcadas.


<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- MARKDOWN LINKS & IMAGES -->
<!-- https://www.markdownguide.org/basic-syntax/#reference-style-links -->

<!-- Shields.io badges. You can a comprehensive list with many more badges at: https://github.com/inttter/md-badges -->
[python-url]: https://www.python.org/
[tensorflow-url]: https://www.tensorflow.org/
[opencv-url]: https://www.opencv.org/
[arduino-url]: https://www.arduino.cc/
[Python-badge]: https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=fff
[Arduino-badge]: https://img.shields.io/badge/Arduino-008184.svg?logo=arduino
[OpenCV-badge]: https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=fff
[TensorFlow-badge]: https://img.shields.io/badge/TensorFlow-ff8f00?logo=tensorflow&logoColor=white
