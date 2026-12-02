import { Button, InputAdornment, Stack, TextField, Typography } from '@mui/material';
import IconifyIcon from 'components/base/IconifyIcon';
import { useBreakpoints } from 'providers/useBreakpoints';
import { FormEvent, useState } from 'react';

interface SendAmountInputProps {
  recipientName?: string;
}

const SendAmountInput = ({ recipientName }: SendAmountInputProps) => {
  const { up } = useBreakpoints();
  const upMd = up('md');
  const [amount, setAmount] = useState('');
  const [message, setMessage] = useState('');

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const parsedAmount = Number(amount);

    if (!recipientName) {
      setMessage('Select a recipient before sending.');
      return;
    }
    if (!Number.isFinite(parsedAmount) || parsedAmount <= 0) {
      setMessage('Enter a valid amount greater than zero.');
      return;
    }

    setMessage(
      `Preview ready for ${recipientName}: ${parsedAmount.toLocaleString()}. No payment was sent; a payment partner is not connected.`,
    );
  };

  return (
    <Stack
      component="form"
      onSubmit={handleSubmit}
      direction="row"
      sx={{
        justifyContent: 'space-between',
        alignItems: 'center',
        width: 1,
        px: 0.5,
        gap: { xs: 1.5, sm: 3 },
      }}
    >
      <Typography
        fontWeight="regular"
        color="text.secondary"
        whiteSpace="nowrap"
        sx={{ fontSize: { xs: 'caption.fontSize', md: 'body2.fontSize' } }}
      >
        Write Amount
      </Typography>
      <TextField
        type="number"
        placeholder="525.50"
        value={amount}
        onChange={(event) => {
          setAmount(event.target.value);
          setMessage('');
        }}
        inputProps={{ min: 0, step: '0.01' }}
        helperText={message}
        error={Boolean(message)}
        InputProps={{
          endAdornment: (
            <InputAdornment position="start">
              <Button
                variant="contained"
                color="primary"
                type="submit"
                size={upMd ? 'large' : 'medium'}
                sx={{
                  borderRadius: 'inherit',
                  minWidth: { xs: 80, sm: 120 },
                }}
                endIcon={<IconifyIcon icon="ph:telegram-logo" color="common.white" />}
              >
                Preview
              </Button>
            </InputAdornment>
          ),
        }}
        size={upMd ? 'medium' : 'small'}
        variant="filled"
        sx={() => ({
          '& .MuiFilledInput-root': {
            paddingRight: 0,
            borderRadius: 40,
          },
          '& .MuiInputAdornment-root': {
            borderRadius: 40,
          },

          '&::placeholder': {
            color: 'text.secondary',
            ml: 5,
          },
        })}
      />
    </Stack>
  );
};

export default SendAmountInput;
