# Caipyra 2027 Site

Esse repositório contém o código-fonte do site da Caipyra 2027.

Para rodar o site execute localmente o comando `make run-website` no terminal. Como é apenas
um HTML simples não teria a necessidade de um servidor web, mas para facilitar as nossas vidas podemos usar.

Se você precisar modificar o CSS os arquivos estão na raiz do projeto:
- [font-faces.css](fonts-faces.css): nesse arquivo você pode modificar as fontes utilizadas no site.
- [tailwind.css](tailwind.css): nesse arquivo você pode modificar o CSS do site.

Toda vez que você modificar o CSS execute o comando `bun run build` para atualizar o arquivo [src/static/css/tailwind.css](src/static/css/tailwind.css).
