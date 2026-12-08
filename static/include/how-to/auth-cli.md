{{< tabs >}}
{{% tab name="Viam account" %}}

```sh {class="command-line" data-prompt="$"}
viam login
```

The CLI prints a URL and waits until you approve the sign-in in a browser. It opens the browser for you when it can; if it can't, open the URL yourself on any device. Follow the instructions to complete the sign-in.

{{% /tab %}}
{{% tab name="API key" %}}

Use an organization, location, or machine API key and its key ID in the following command:

```sh {class="command-line" data-prompt="$"}
viam login api-key --key-id <api-key-id> --key <api-key>
```

{{% /tab %}}
{{< /tabs >}}
